#!/usr/bin/env node
/**
 * 百炼托管 MCP 批量调用器：把「联网搜索增强版 EnhancedSearch」与「网页解析 WebFetch」的额度打满，
 * 正文只落盘不进对话上下文。
 *
 * 用法：
 *   node mcp-burn.mjs --key-file <path> [--out <dir>] [--searches 10] [--fetches 101] [--dry]
 *   key-file 内容 = 普通百炼 API Key（sk- 开头）。sk-sp- 开头的 Token Plan key 会被网关拒（401 InvalidApiKey）。
 *
 * 流程：
 *   1) 对两个服务各做一次 initialize + tools/list，把工具与入参 schema 写到 <out>/tools.json
 *   2) 按 schema 自动挑工具与参数名（query / url 类字段）
 *   3) 跑 N 次搜索，收集结果里的 URL
 *   4) 跑 M 次网页解析（搜索得到的 URL 优先，不足则用 --seed-file 补），每页正文写 <out>/pages/<n>.md
 *   5) 全程记 <out>/manifest.jsonl，结尾打印计数摘要
 */
import fs from 'node:fs'
import path from 'node:path'

const SERVICES = {
  EnhancedSearch: 'https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp',
  WebFetch: 'https://dashscope.aliyuncs.com/api/v1/mcps/WebFetch/mcp',
}

function arg(name, dflt) {
  const i = process.argv.indexOf('--' + name)
  return i === -1 ? dflt : process.argv[i + 1]
}
const keyFile = arg('key-file', '')
const out = path.resolve(arg('out', 'D:/腾讯AI/yt/tmp/mcp-burn'))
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
  constructor(url) { this.url = url; this.sid = null; this.id = 0; this.tools = [] }
  async send(method, params, isNotification = false) {
    const body = isNotification ? { jsonrpc: '2.0', method, params } : { jsonrpc: '2.0', id: ++this.id, method, params }
    const headers = {
      'Content-Type': 'application/json',
      'Accept': 'application/json, text/event-stream',
      'Authorization': `Bearer ${key}`,
    }
    if (this.sid) headers['Mcp-Session-Id'] = this.sid
    const r = await fetch(this.url, { method: 'POST', headers, body: JSON.stringify(body), signal: AbortSignal.timeout(60000) })
    const sid = r.headers.get('mcp-session-id')
    if (sid) this.sid = sid
    const text = await r.text()
    const dataLine = text.split('\n').find(l => l.startsWith('data:'))
    const payload = dataLine ? dataLine.slice(5).trim() : text
    let json = null
    try { json = JSON.parse(payload) } catch { json = { raw: payload.slice(0, 2000) } }
    if (!r.ok) throw Object.assign(new Error(`HTTP ${r.status}: ${(json.error?.message || json.message || payload).toString().slice(0, 300)}`), { status: r.status, json })
    return json
  }
  async connect() {
    const init = await this.send('initialize', { protocolVersion: '2024-11-05', capabilities: {}, clientInfo: { name: 'mcp-burn', version: '1' } })
    await this.send('notifications/initialized', {}, true)
    const list = await this.send('tools/list', {})
    this.tools = list.result?.tools ?? []
    return init.result?.serverInfo ?? null
  }
  async call(name, args) {
    const res = await this.send('tools/call', { name, arguments: args })
    if (res.error) throw new Error(`jsonrpc ${res.error.code}: ${res.error.message}`)
    const c = res.result?.content ?? []
    const text = c.filter(b => b.type === 'text').map(b => b.text).join('\n')
    return { text, isError: !!res.result?.isError, raw: res.result }
  }
}

/** 从工具 schema 里猜参数名：搜索用 query/keyword/text，解析用 url/uri/link */
function pickArgName(tools, want) {
  const t = tools[0]
  const props = Object.keys(t?.inputSchema?.properties ?? {})
  const hit = props.find(p => want.some(w => p.toLowerCase().includes(w)))
  return { tool: t?.name, field: hit ?? props[0], required: t?.inputSchema?.required ?? [] }
}

async function pool(items, size, worker) {
  const queue = items.map((v, i) => ({ v, i }))
  const results = new Array(items.length)
  let fails = 0
  const runners = Array.from({ length: Math.min(size, items.length) }, async () => {
    while (queue.length) {
      const { v, i } = queue.shift()
      try { results[i] = await worker(v, i) } catch (e) { results[i] = { error: String(e.message || e).slice(0, 300) }; fails++ }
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

if (dry) { console.log(JSON.stringify({ out, queries: queries.length, seeds: seeds.length, maxSearches, maxFetches, conc }, null, 1)); process.exit(0) }

const search = new Mcp(SERVICES.EnhancedSearch)
const fetcher = new Mcp(SERVICES.WebFetch)

console.log('connecting...')
const [sInfo, fInfo] = await Promise.all([search.connect(), fetcher.connect()])
fs.writeFileSync(path.join(out, 'tools.json'), JSON.stringify({ EnhancedSearch: search.tools, WebFetch: fetcher.tools }, null, 2))
console.log('server:', JSON.stringify(sInfo), JSON.stringify(fInfo))
const sSel = pickArgName(search.tools, ['query', 'keyword', 'text', 'q'])
const fSel = pickArgName(fetcher.tools, ['url', 'uri', 'link'])
console.log('search tool:', sSel.tool, 'field:', sSel.field)
console.log('fetch tool:', fSel.tool, 'field:', fSel.field)
log({ kind: 'meta', sSel, fSel, sInfo, fInfo })

// ---- 1. 搜索（额度 1：EnhancedSearch）
const usedQueries = queries.slice(0, maxSearches)
const sRun = await pool(usedQueries, conc, async (q) => {
  const r = await search.call(sSel.tool, { [sSel.field]: q })
  fs.writeFileSync(path.join(out, `search-${Buffer.from(q).toString('hex').slice(0, 16)}.md`), `# ${q}\n\n${r.text}\n`)
  log({ kind: 'search', q, chars: r.text.length, isError: r.isError })
  return r.text
})
console.log(`searches done=${sRun.results.filter(x => x && !x.error).length}/${usedQueries.length} fails=${sRun.fails}`)

// ---- 2. 收集 URL
const urls = []
for (const t of sRun.results) {
  if (!t || t.error) continue
  for (const m of t.matchAll(/https?:\/\/[^\s)\]"'<>]+/g)) urls.push(m[0])
}
const uniq = [...new Set(urls.concat(seeds))].filter(u => !/\.(png|jpg|jpeg|gif|svg|css|js|ico|webp|pdf|zip)$/i.test(u))
const toFetch = uniq.slice(0, maxFetches)
console.log(`urls collected=${uniq.length} toFetch=${toFetch.length}`)

// ---- 3. 网页解析（额度 2：WebFetch）
const fRun = await pool(toFetch, conc, async (u, i) => {
  const r = await fetcher.call(fSel.tool, { [fSel.field]: u })
  const body = r.text.length > 400000 ? r.text.slice(0, 400000) + '\n[TRUNCATED]' : r.text
  fs.writeFileSync(path.join(out, 'pages', `${String(i + 1).padStart(3, '0')}.md`), `URL: ${u}\n\n${body}\n`)
  log({ kind: 'fetch', url: u, chars: r.text.length, isError: r.isError })
  return { url: u, chars: r.text.length }
})
const ok = fRun.results.filter(x => x && !x.error)
console.log(`fetches done=${ok.length}/${toFetch.length} fails=${fRun.fails} bytes=${ok.reduce((a, b) => a + (b.chars || 0), 0)}`)
console.log(`OUT=${out}`)
