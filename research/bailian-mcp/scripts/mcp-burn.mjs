#!/usr/bin/env node
/**
 * 百炼托管 MCP 批量调用器：把「联网搜索增强版 EnhancedSearch」与「网页解析 WebFetch」的额度打满，
 * 正文只落盘不进对话上下文。
 *
 * 用法：
 *   node mcp-burn.mjs --key-file <path> [--out <dir>] [--searches 10] [--fetches 101] [--conc 3] [--dry]
 *                     [--seed-file urls.txt] [--query-file queries.txt]
 *   key-file 内容 = 普通百炼 API Key（sk- 开头）。sk-sp- 开头的 Token Plan key 会被网关拒（401 InvalidApiKey）。
 *
 * 协议口径（MCP 2025-06-18，https://modelcontextprotocol.io/specification/2025-06-18/basic/transports）：
 *   - initialize 之后的每个请求 MUST 带 MCP-Protocol-Version（值取协商结果）
 *   - 会话过期：带旧 Mcp-Session-Id 的请求返回 HTTP 404 -> 重开新会话，且新的 initialize 不带旧会话头
 *   - 通知/响应的 POST 应回 202 且无 body；请求的响应可能是 application/json 或 text/event-stream，两种都要会解
 *   - 断连不等于取消：放弃前发 notifications/cancelled，否则服务端可能仍在跑并计入额度
 *   - 不再用会话时 SHOULD 发 DELETE + Mcp-Session-Id（服务端可 405，忽略即可）
 *   - 2025-06-18 已移除 JSON-RPC batching，批量只能逐条 POST
 *   - 工具结果：协议错误看 JSON-RPC error，执行错误看 result.isError；structuredContent 优先于 text
 *   - tools/list 有分页：必须跟 nextCursor 翻完，否则工具超过一页就漏
 */
import fs from 'node:fs'
import path from 'node:path'
import os from 'node:os'
import { randomUUID, createHash } from 'node:crypto'

// 端点可用环境变量改指本地 mock（test_mcp_burn.py 离线自测用），不设时走线上地址
const SERVICES = {
  EnhancedSearch: process.env.MCP_BURN_SEARCH_URL || 'https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp',
  WebFetch: process.env.MCP_BURN_FETCH_URL || 'https://dashscope.aliyuncs.com/api/v1/mcps/WebFetch/mcp',
}
const PROTOCOL = '2025-06-18'

function arg(name, dflt) {
  const i = process.argv.indexOf('--' + name)
  if (i === -1) return dflt
  const v = process.argv[i + 1]
  return v === undefined || v.startsWith('--') ? dflt : v
}
const keyFile = arg('key-file', '')
const defaultOut = process.env.WB_DATA_ROOT
  ? path.join(process.env.WB_DATA_ROOT, 'yt/tmp/mcp-burn')
  : path.resolve(os.tmpdir(), 'mcp-burn')
const out = path.resolve(arg('out', defaultOut))
const maxSearches = Number(arg('searches', 10))
const maxFetches = Number(arg('fetches', 101))
const conc = Number(arg('conc', 3))
const seedFile = arg('seed-file', '')
const queryFile = arg('query-file', '')
const dry = process.argv.includes('--dry')

const key = (keyFile && fs.existsSync(keyFile) ? fs.readFileSync(keyFile, 'utf8') : process.env.DASHSCOPE_API_KEY || '').trim()
if (!key && !dry) { console.error('NO_KEY: 用 --key-file 指向存有 sk- 密钥的文件，或设置 DASHSCOPE_API_KEY'); process.exit(2) }
if (key.startsWith('sk-sp-')) console.error('WARN: sk-sp- 是 Token Plan key，MCP 网关会 401；需要普通 sk- 密钥')

fs.mkdirSync(path.join(out, 'pages'), { recursive: true })
const manifest = fs.createWriteStream(path.join(out, 'manifest.jsonl'), { flags: 'a' })
const log = (rec) => manifest.write(JSON.stringify({ ts: new Date().toISOString(), ...rec }) + '\n')

class Mcp {
  constructor(url) { this.url = url; this.sid = null; this.protocol = PROTOCOL; this.id = 0; this.tools = [] }

  headers(withSession = true) {
    const h = {
      'Content-Type': 'application/json',
      'Accept': 'application/json, text/event-stream',
      'Authorization': `Bearer ${key}`,
      'MCP-Protocol-Version': this.protocol,        // 规范要求 initialize 之后每个请求都带
    }
    if (withSession && this.sid) h['Mcp-Session-Id'] = this.sid
    return h
  }

  /** 解析响应：可能是裸 JSON，也可能是 SSE 帧（data: {...}），还可能多帧（兼容 CRLF） */
  static parse(text) {
    if (!text) return null
    const raw = String(text).replace(/\r\n/g, '\n')
    if (raw.trimStart().startsWith('{')) { try { return JSON.parse(raw) } catch {} }
    const events = raw.split('\n\n').map(b => {
      const data = b.split('\n').filter(l => l.startsWith('data:')).map(l => l.slice(5).trim()).join('\n')
      if (!data) return null
      try { return JSON.parse(data) } catch { return null }
    }).filter(Boolean)
    // 取最后一个带 result/error 的帧
    return events.reverse().find(e => e && (e.result || e.error)) ?? events[0] ?? { raw: raw.slice(0, 2000) }
  }

  async send(method, params, isNotification = false) {
    const body = isNotification
      ? { jsonrpc: '2.0', method, params }
      : { jsonrpc: '2.0', id: ++this.id, method, params }
    const ac = new AbortController()
    const timer = setTimeout(() => {
      // 断连不等于取消：尽力补发 notifications/cancelled
      ac.abort()
      this.send('notifications/cancelled', { requestId: body.id, reason: 'client timeout' }, true).catch(() => {})
    }, 90000)
    let r
    try {
      r = await fetch(this.url, { method: 'POST', headers: this.headers(), body: JSON.stringify(body), signal: ac.signal })
    } finally { clearTimeout(timer) }
    const sid = r.headers.get('mcp-session-id')
    if (sid) this.sid = sid
    const text = await r.text()
    const json = Mcp.parse(text)
    if (r.status === 404 && this.sid) {          // 会话已被服务端终止 -> 重开
      this.sid = null
      throw Object.assign(new Error('SESSION_EXPIRED(404)'), { sessionExpired: true })
    }
    if (!r.ok) throw Object.assign(new Error(`HTTP ${r.status}: ${String(json?.error?.message ?? json?.message ?? text).slice(0, 300)}`), { status: r.status, json })
    return json
  }

  async connect() {
    this.sid = null                                    // 新 initialize 绝不带旧会话头（规范 MUST）
    const init = await this.send('initialize', {
      protocolVersion: PROTOCOL, capabilities: {}, clientInfo: { name: 'mcp-burn', version: '2' },
    })
    const negotiated = init?.result?.protocolVersion
    if (negotiated) this.protocol = negotiated
    await this.send('notifications/initialized', {}, true)
    // tools/list 分页翻完
    this.tools = []
    let cursor
    for (let page = 0; page < 20; page++) {
      const res = await this.send('tools/list', cursor ? { cursor } : {})
      this.tools.push(...(res?.result?.tools ?? []))
      cursor = res?.result?.nextCursor
      if (!cursor) break
    }
    return init?.result?.serverInfo ?? null
  }

  /** 会话过期后重开：并发 worker 同时撞 404 时只重连一次 */
  async reconnect() {
    if (!this._reconnecting) this._reconnecting = this.connect().finally(() => { this._reconnecting = null })
    return this._reconnecting
  }

  async call(name, args, requestId = randomUUID()) {
    const res = await this.send('tools/call', { name, arguments: args })
    if (res?.error) throw new Error(`protocol-error ${res.error.code}: ${res.error.message}`)
    const r = res?.result ?? {}
    const blocks = r.content ?? []
    const text = blocks.filter(b => b.type === 'text').map(b => b.text).join('\n')
    const nonText = blocks.filter(b => b.type !== 'text').map(b => b.type)
    const structured = r.structuredContent === undefined ? '' : JSON.stringify(r.structuredContent, null, 1)
    return { text: structured || text, plain: text, structured: !!structured, nonText, isError: !!r.isError, raw: r }
  }

  async close() {   // 不再用会话时 SHOULD DELETE（服务端可 405，忽略）
    if (!this.sid) return
    try { await fetch(this.url, { method: 'DELETE', headers: this.headers(), signal: AbortSignal.timeout(10000) }) } catch {}
  }
}

/** 从工具 schema 里挑参数名：搜索用 query/keyword/text，解析用 url/uri/link */
function pickArgName(tools, want) {
  const t = tools[0]
  const props = Object.keys(t?.inputSchema?.properties ?? {})
  const hit = props.find(p => want.some(w => p.toLowerCase().includes(w)))
  return { tool: t?.name, field: hit ?? props[0], required: t?.inputSchema?.required ?? [] }
}

async function pool(items, size, worker, reconnect) {
  const queue = items.map((v, i) => ({ v, i }))
  const results = new Array(items.length)
  let fails = 0
  const runners = Array.from({ length: Math.min(size, items.length) }, async () => {
    while (queue.length) {
      const { v, i } = queue.shift()
      for (let attempt = 0; attempt < 2; attempt++) {
        try { results[i] = await worker(v, i); break }
        catch (e) {
          if (e.sessionExpired && attempt === 0) {   // 会话 404：先真重连（新 initialize 不带旧会话头）再重试一次
            await new Promise(r => setTimeout(r, 300))
            try { await reconnect?.() } catch (re) { console.error('reconnect failed:', re.message || re) }
            continue
          }
          results[i] = { error: String(e.message || e).slice(0, 300) }; fails++; break
        }
      }
    }
  })
  await Promise.all(runners)
  return { results, fails }
}

const DEFAULT_QUERIES = [
  '多智能体编排框架 2026 对比 LangGraph AutoGen CrewAI OpenAI Agents SDK',
  '子代理 上下文隔离 结果汇总 最佳实践 2026',
  '共享任务板 依赖 DAG agent 协作 模式',
  'MCP Streamable HTTP 会话头 鉴权 最佳实践 2026',
  '大模型 联网搜索 工具 结果质量 评估基准 2026',
  '网页正文抽取 库 对比 readability trafilatura 2026',
  'Agent 技能库 skill 设计 触发词 评估 2026',
  '提示词注入 网页内容 风险 防御 2026',
  '本地知识库 检索增强 与 联网搜索 路由 策略',
  'AI 编码代理 长任务 目标 续跑 机制 2026',
]
const queries = (queryFile && fs.existsSync(queryFile)
  ? fs.readFileSync(queryFile, 'utf8').split('\n')
  : DEFAULT_QUERIES.slice(0, maxSearches)).map(s => s.trim()).filter(Boolean).slice(0, maxSearches)
const seeds = seedFile && fs.existsSync(seedFile)
  ? fs.readFileSync(seedFile, 'utf8').split('\n').map(s => s.trim()).filter(Boolean) : []

if (dry) { console.log(JSON.stringify({ out, queries: queries.length, seeds: seeds.length, maxSearches, maxFetches, conc, PROTOCOL }, null, 1)); process.exit(0) }

const search = new Mcp(SERVICES.EnhancedSearch)
const fetcher = new Mcp(SERVICES.WebFetch)

console.log('connecting...')
const [sInfo, fInfo] = await Promise.all([search.connect(), fetcher.connect()])
fs.writeFileSync(path.join(out, 'tools.json'), JSON.stringify({
  EnhancedSearch: { serverInfo: sInfo, protocol: search.protocol, tools: search.tools },
  WebFetch: { serverInfo: fInfo, protocol: fetcher.protocol, tools: fetcher.tools },
}, null, 2))
console.log('negotiated protocol:', search.protocol, fetcher.protocol)
const sSel = pickArgName(search.tools, ['query', 'keyword', 'text', 'q'])
const fSel = pickArgName(fetcher.tools, ['url', 'uri', 'link'])
if (!sSel.tool || !sSel.field) { console.error('SCHEMA: EnhancedSearch tools/list 没给出可调用的搜索工具/参数名'); process.exit(3) }
if (!fSel.tool || !fSel.field) { console.error('SCHEMA: WebFetch tools/list 没给出可调用的解析工具/参数名'); process.exit(3) }
console.log('search tool:', sSel.tool, 'field:', sSel.field, '| fetch tool:', fSel.tool, 'field:', fSel.field)
log({ kind: 'meta', sSel, fSel, sInfo, fInfo, protocol: search.protocol })

// ---- 1. 搜索（额度 1：EnhancedSearch）
const sRun = await pool(queries, conc, async (q) => {
  const r = await search.call(sSel.tool, { [sSel.field]: q })
  const file = path.join(out, `search-${createHash('sha256').update(q).digest('hex').slice(0, 16)}.md`)   // 全串哈希：中文查询共享前 2-3 字时旧的 16 位 hex 前缀会撞名互相覆盖
  fs.writeFileSync(file, `# ${q}\n\n${r.text}\n`)
  log({ kind: 'search', q, chars: r.text.length, isError: r.isError, structured: r.structured, nonText: r.nonText })
  if (r.isError) throw new Error('tool reported isError')
  return r.text
}, () => search.reconnect())
console.log(`searches ok=${sRun.results.filter(x => x && !x.error).length}/${queries.length} fails=${sRun.fails}`)

// ---- 2. 收集 URL
const urls = []
for (const t of sRun.results) {
  if (!t || t.error) continue
  for (const m of t.matchAll(/https?:\/\/[^\s)\]"'<>]+/g)) urls.push(m[0])
}
const uniq = [...new Set(urls.concat(seeds))].filter(u => !/\.(png|jpg|jpeg|gif|svg|css|js|ico|webp|zip)$/i.test(u))
const toFetch = uniq.slice(0, maxFetches)
console.log(`urls collected=${uniq.length} toFetch=${toFetch.length}`)

// ---- 3. 网页解析（额度 2：WebFetch）
const fRun = await pool(toFetch, conc, async (u, i) => {
  const r = await fetcher.call(fSel.tool, { [fSel.field]: u })
  const body = r.text.length > 400000 ? r.text.slice(0, 400000) + '\n[TRUNCATED]' : r.text
  fs.writeFileSync(path.join(out, 'pages', `${String(i + 1).padStart(3, '0')}.md`), `URL: ${u}\n\n${body}\n`)
  log({ kind: 'fetch', url: u, chars: r.text.length, isError: r.isError, structured: r.structured, nonText: r.nonText })
  if (r.isError) throw new Error('tool reported isError')
  return { url: u, chars: r.text.length }
}, () => fetcher.reconnect())
const ok = fRun.results.filter(x => x && !x.error)
console.log(`fetches ok=${ok.length}/${toFetch.length} fails=${fRun.fails} bytes=${ok.reduce((a, b) => a + (b.chars || 0), 0)}`)
await Promise.all([search.close(), fetcher.close()])
console.log(`OUT=${out}`)
