#!/usr/bin/env node
/**
 * plugin-market-triage —— DSH 插件市场选品
 *
 *   node triage.mjs pull                     # 从国内 npm 镜像拉目录（约 7 MB）
 *   node triage.mjs list --stars 50 --limit 20
 *   node triage.mjs list --cat tools,workflow --q 记忆
 *   node triage.mjs show owner/name
 *   node triage.mjs localizable               # 只用只读能力、可被本地技能替代的条目
 *
 * 目录来源：npm 包 dsh-plugin-catalog（awesome-dsh-plugin.com/plugins.json 的镜像版），
 * 走 mirrors.cloud.tencent.com，国内比 GitHub Pages 稳定。
 */
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

const CACHE = path.join(process.env.DSH_MARKET_CACHE || path.join(os.tmpdir(), 'dsh-triage'), 'plugins.json');
const REGISTRY = 'https://mirrors.cloud.tencent.com/npm/dsh-plugin-catalog';

function pull() {
  fs.mkdirSync(path.dirname(CACHE), { recursive: true });
  const meta = JSON.parse(execFileSync('curl.exe', ['-sS', '--max-time', '30', REGISTRY], { encoding: 'utf8' }));
  const ver = meta['dist-tags'].latest;
  const tarball = meta.versions[ver].dist.tarball;
  const tgz = path.join(path.dirname(CACHE), 'catalog.tgz');
  execFileSync('curl.exe', ['-sS', '--max-time', '180', '-o', tgz, tarball]);
  const dir = path.join(path.dirname(CACHE), 'x');
  fs.rmSync(dir, { recursive: true, force: true });
  fs.mkdirSync(dir, { recursive: true });
  execFileSync('tar', ['-xzf', tgz, '-C', dir]);
  fs.copyFileSync(path.join(dir, 'package', 'plugins.json'), CACHE);
  const j = JSON.parse(fs.readFileSync(CACHE, 'utf8'));
  console.log(`目录已更新：${ver} · ${j.count} 个插件 · ${CACHE}`);
}

function load() {
  if (!fs.existsSync(CACHE)) {
    console.error(`还没有目录缓存，先跑：node ${path.basename(process.argv[1])} pull`);
    process.exit(1);
  }
  return JSON.parse(fs.readFileSync(CACHE, 'utf8')).plugins;
}

const zh = p => (p.description && (p.description.zh || p.description.en)) || '';
const short = (s, n = 120) => s.replace(/\s+/g, ' ').slice(0, n);

function riskOf(p) {
  const caps = p.capabilities || [];
  const hot = caps.filter(c => ['shell', 'network', 'credentials', 'env', 'dynamic-code', 'host-runtime'].includes(c));
  if (hot.length >= 3) return '高';
  if (hot.length > 0) return '中';
  return '低';
}

function cmdList(opts) {
  const all = load();
  let rows = all;
  if (opts.stars) rows = rows.filter(p => (p.stars || 0) >= Number(opts.stars));
  if (opts.cat) {
    const cats = opts.cat.split(',').map(s => s.trim());
    rows = rows.filter(p => cats.includes(p.category));
  }
  if (opts.q) {
    const q = opts.q.toLowerCase();
    rows = rows.filter(p => (p.name + ' ' + p.owner + ' ' + zh(p)).toLowerCase().includes(q));
  }
  rows = rows.sort((a, b) => (b.stars || 0) - (a.stars || 0)).slice(0, Number(opts.limit || 20));
  console.log(`命中 ${rows.length} 条\n`);
  for (const p of rows) {
    console.log(`[${p.stars || 0}★ ${p.category} 风险${riskOf(p)}] ${p.owner}/${p.name}`);
    console.log(`  ${short(zh(p))}`);
    if (p.install) console.log(`  装：${p.install}`);
    console.log();
  }
}

function cmdShow(key) {
  const p = load().find(x => `${x.owner}/${x.name}` === key || `${x.owner}/${x.name}#${x.subpath}` === key || x.name === key);
  if (!p) return console.error('没找到：' + key);
  console.log(JSON.stringify({
    name: `${p.owner}/${p.name}`, category: p.category, stars: p.stars,
    description: zh(p), capabilities: p.capabilities,
    redLines: p.capabilityRedLines, npm: p.npm, install: p.install, page: p.page,
  }, null, 2));
}

function cmdLocalizable() {
  const safe = new Set(['fs-read']);
  const rows = load()
    .filter(p => {
      const caps = p.capabilities || [];
      return caps.length === 0 || caps.every(c => safe.has(c));
    })
    .filter(p => (p.stars || 0) >= 20)
    .sort((a, b) => (b.stars || 0) - (a.stars || 0))
    .slice(0, Number(process.argv[3] || 25));
  console.log(`可本地复刻（无 shell/网络/凭证能力）${rows.length} 条\n`);
  for (const p of rows) {
    console.log(`[${p.stars}★ ${p.category}] ${p.owner}/${p.name}`);
    console.log(`  ${short(zh(p), 140)}\n`);
  }
}

const [action, ...rest] = process.argv.slice(2);
const opts = {};
for (let i = 0; i < rest.length; i++) {
  if (rest[i].startsWith('--')) { opts[rest[i].slice(2)] = rest[i + 1] && !rest[i + 1].startsWith('--') ? rest[++i] : true; }
}
if (action === 'pull') pull();
else if (action === 'list') cmdList(opts);
else if (action === 'show') cmdShow(rest[0]);
else if (action === 'localizable') cmdLocalizable();
else {
  console.log('用法: pull | list [--stars N] [--cat a,b] [--q kw] [--limit N] | show owner/name | localizable [N]');
}
