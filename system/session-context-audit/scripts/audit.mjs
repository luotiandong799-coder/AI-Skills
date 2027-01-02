#!/usr/bin/env node
/**
 * session-context-audit —— 会话上下文成本体检
 * 用法:
 *   node audit.mjs                 # 扫最新会话
 *   node audit.mjs <文件或目录>     # 指定会话 / 会话目录
 *   node audit.mjs --json          # 输出 JSON 而不是 Markdown
 *
 * 数据源: $DSH_HOME/sessions/ 下的 session.v4.jsonl.zstd（按目录递归）
 * 会话日志是「多个 zstd 帧 + 每帧一段 JSONL」拼接，必须逐帧解压。
 */
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import os from 'node:os';

const ZSTD_MAGIC = 0xfd2fb528;
const SKIPPABLE_MIN = 0x184d2a50;
const SKIPPABLE_MAX = 0x184d2a5f;

function walk(dir) {
  const out = [];
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) out.push(...walk(p));
    else out.push(p);
  }
  return out;
}

// 按帧头/块头里的长度字段算帧边界，不能按 4 字节 magic 扫（压缩负载可能碰巧含 magic）。
// 截断/损坏的尾帧直接停，前面已完整解析的帧照常保留。
function scanZstdFrames(buf) {
  const frames = [];
  let offset = 0;
  while (offset + 4 <= buf.length) {
    const start = offset;
    const magic = buf.readUInt32LE(offset);
    if (magic >= SKIPPABLE_MIN && magic <= SKIPPABLE_MAX) {
      if (offset + 8 > buf.length) break;
      const end = offset + 8 + buf.readUInt32LE(offset + 4);
      if (end > buf.length) break;
      offset = end;
      continue;
    }
    if (magic !== ZSTD_MAGIC) break;
    offset += 4;
    if (offset >= buf.length) break;
    const descriptor = buf[offset++];
    if (descriptor & 0x08) break; // reserved bit
    const contentSizeFlag = descriptor >>> 6;
    const singleSegment = (descriptor & 0x20) !== 0;
    const hasChecksum = (descriptor & 0x04) !== 0;
    const dictFlag = descriptor & 0x03;
    const dictBytes = dictFlag === 3 ? 4 : dictFlag;
    const contentSizeBytes = contentSizeFlag === 0 ? (singleSegment ? 1 : 0) : 1 << contentSizeFlag;
    offset += (singleSegment ? 0 : 1) + dictBytes + contentSizeBytes;
    if (offset > buf.length) break;
    let last = false;
    let complete = true;
    while (!last) {
      if (offset + 3 > buf.length) { complete = false; break; }
      const header = buf.readUIntLE(offset, 3);
      offset += 3;
      last = (header & 1) !== 0;
      const type = (header >>> 1) & 3;
      if (type === 3) { complete = false; break; }
      const payloadBytes = type === 1 ? 1 : header >>> 3;
      if (offset + payloadBytes > buf.length) { complete = false; break; }
      offset += payloadBytes;
    }
    if (!complete) break;
    if (hasChecksum) {
      if (offset + 4 > buf.length) break;
      offset += 4;
    }
    frames.push([start, offset]);
  }
  return frames;
}

function decodeSession(file) {
  const buf = fs.readFileSync(file);
  const parts = [];
  for (const [start, end] of scanZstdFrames(buf)) {
    try { parts.push(zlib.zstdDecompressSync(buf.subarray(start, end)).toString('utf8')); }
    catch (e) { /* 单帧校验失败跳过，不影响其他完整帧 */ }
  }
  return parts.join('').split('\n').filter(Boolean).map(l => {
    try { return JSON.parse(l); } catch { return null; }
  }).filter(Boolean);
}

function textOf(content) {
  if (!Array.isArray(content)) return '';
  return content.filter(c => c && typeof c.text === 'string').map(c => c.type === 'reasoning' ? c.text : c.text).join('');
}

function bytes(s) { return Buffer.byteLength(s || '', 'utf8'); }

function analyse(events, file) {
  const header = events.find(e => e.type === 'session') || {};
  const perTool = new Map();     // name -> {calls, args, results}
  const callIndex = new Map();   // callId -> {name, argBytes}
  const stepStart = new Map();   // turn:step -> time
  const stepDur = [];            // {turn, step, ms}
  const counts = {};
  let reasoningChars = 0, answerChars = 0, userChars = 0;
  let firstTime = Infinity, lastTime = 0;
  const userTexts = [];

  for (const e of events) {
    counts[e.type] = (counts[e.type] || 0) + 1;
    if (typeof e.time === 'number') { firstTime = Math.min(firstTime, e.time); lastTime = Math.max(lastTime, e.time); }
    const d = e.data || {};

    if (e.type === 'user/message') {
      const t = textOf(d.content); userChars += bytes(t); userTexts.push(t.slice(0, 40));
    }
    if (e.type === 'assistant/message') {
      for (const c of (d.message?.content || [])) {
        if (c.type === 'reasoning') reasoningChars += bytes(c.text);
        else if (c.type === 'text') answerChars += bytes(c.text);
      }
    }
    if (e.type === 'tool/call') {
      const b = bytes(d.arguments || '');
      callIndex.set(d.callId, { name: d.name, argBytes: b });
      const rec = perTool.get(d.name) || { calls: 0, args: 0, results: 0 };
      rec.calls++; rec.args += b; perTool.set(d.name, rec);
    }
    if (e.type === 'tool/result') {
      const call = callIndex.get(d.toolCallId || d.message?.source?.callId);
      const name = call?.name || 'unknown';
      const rec = perTool.get(name) || { calls: 0, args: 0, results: 0 };
      rec.results += bytes(textOf(d.message?.content)); perTool.set(name, rec);
    }
    if (e.type === 'step/start') stepStart.set(`${d.turn}:${d.step}`, e.time);
    if (e.type === 'step/end') {
      const key = `${d.turn}:${d.step}`;
      const t0 = stepStart.get(key);
      if (t0) stepDur.push({ turn: d.turn, step: d.step, ms: e.time - t0 });
    }
  }

  const tools = [...perTool.entries()]
    .map(([name, r]) => ({ name, ...r, total: r.args + r.results }))
    .sort((a, b) => b.total - a.total);
  const totalTool = tools.reduce((s, t) => s + t.total, 0);

  return {
    file, sessionId: header.id, preset: header.agentPreset, cwd: header.cwd,
    createdAt: header.createdAt,
    turns: counts['turn/end'] || 0,
    steps: counts['step/start'] || 0,
    toolCalls: counts['tool/call'] || 0,
    msgs: { user: counts['user/message'] || 0, assistant: counts['assistant/message'] || 0 },
    chars: { user: userChars, reasoning: reasoningChars, answer: answerChars },
    tools, totalTool,
    slowest: stepDur.sort((a, b) => b.ms - a.ms).slice(0, 8),
    elapsedMs: lastTime - firstTime,
    userTexts,
  };
}

function fmtKB(n) { return n >= 1024 ? `${(n / 1024).toFixed(1)} KB` : `${n} B`; }
function fmtMin(ms) { const s = Math.round(ms / 1000); return s >= 60 ? `${(s / 60).toFixed(1)} 分` : `${s} 秒`; }

function report(a) {
  const L = [];
  L.push(`# 会话上下文体检\n`);
  L.push(`- 文件：\`${a.file}\``);
  L.push(`- 会话：${a.sessionId || '?'}　预设：${a.preset || '?'}`);
  L.push(`- 轮次 ${a.turns} · 步数 ${a.steps} · 工具调用 ${a.toolCalls} · 墙钟 ${fmtMin(a.elapsedMs)}`);
  L.push(`- 字符量：用户 ${fmtKB(a.chars.user)} · 推理 ${fmtKB(a.chars.reasoning)} · 回复 ${fmtKB(a.chars.answer)}\n`);

  L.push(`## 工具成本排行（参数 + 结果字节）\n`);
  L.push(`| 工具 | 调用 | 参数 | 结果 | 合计 | 占比 |`);
  L.push(`|---|---:|---:|---:|---:|---:|`);
  for (const t of a.tools.slice(0, 12)) {
    const pct = a.totalTool ? ((t.total / a.totalTool) * 100).toFixed(1) : '0.0';
    L.push(`| \`${t.name}\` | ${t.calls} | ${fmtKB(t.args)} | ${fmtKB(t.results)} | ${fmtKB(t.total)} | ${pct}% |`);
  }
  const top = a.tools[0];
  L.push(`\n工具输出总量 ${fmtKB(a.totalTool)}。`);
  if (top) L.push(`最大头：\`${top.name}\`（${fmtKB(top.total)}，占 ${((top.total / a.totalTool) * 100).toFixed(1)}%）。`);

  L.push(`\n## 最慢的步\n`);
  L.push(`| 轮:步 | 用时 |`);
  L.push(`|---|---:|`);
  for (const s of a.slowest) L.push(`| ${s.turn}:${s.step} | ${fmtMin(s.ms)} |`);

  L.push(`\n## 优化建议（按影响排序）\n`);
  const tips = [];
  if (top && top.results > 200 * 1024) tips.push(`\`${top.name}\` 单会话回吐 ${fmtKB(top.results)}：改用过滤/head/tail 只取需要的行，或先落盘再 grep。`);
  const repeat = a.tools.find(t => t.calls >= 5);
  if (repeat) tips.push(`\`${repeat.name}\` 被调用 ${repeat.calls} 次：能批量就合并成一次，减少往返。`);
  if (a.chars.reasoning > a.chars.answer * 3) tips.push(`推理字符是回复的 ${(a.chars.reasoning / Math.max(a.chars.answer, 1)).toFixed(1)} 倍：任务本身偏探索，属必要开销；若同题重复探索，先写结论再验证。`);
  if (a.toolCalls / Math.max(a.steps, 1) > 3) tips.push(`每步平均 ${(a.toolCalls / Math.max(a.steps, 1)).toFixed(1)} 次工具调用：串行依赖多，检查是否有无依赖的调用可以并行。`);
  if (!tips.length) tips.push('没有明显浪费。');
  tips.forEach((t, i) => L.push(`${i + 1}. ${t}`));
  return L.join('\n');
}

// ---- main ----
const argv = process.argv.slice(2);
const asJson = argv.includes('--json');
const target = argv.find(a => !a.startsWith('--'));
const home = process.env.DSH_HOME || path.join(os.homedir(), '.dsh');
let file = null;
if (target) {
  const st = fs.statSync(target);
  file = st.isDirectory()
    ? walk(target).filter(f => f.endsWith('.zstd')).sort((x, y) => fs.statSync(y).mtimeMs - fs.statSync(x).mtimeMs)[0]
    : target;
} else {
  const root = path.join(home, 'sessions');
  file = walk(root).filter(f => f.endsWith('.zstd')).sort((x, y) => fs.statSync(y).mtimeMs - fs.statSync(x).mtimeMs)[0];
}
if (!file) { console.error('没找到会话日志'); process.exit(1); }
const a = analyse(decodeSession(file), file);
console.log(asJson ? JSON.stringify(a, null, 2) : report(a));
