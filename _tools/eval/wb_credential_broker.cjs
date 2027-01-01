/*
 * WorkBuddy credential broker for rsi_eval.py
 *
 * Runs under WorkBuddy's own Electron runtime in Node mode:
 *   ELECTRON_RUN_AS_NODE=1 WorkBuddy-app.exe wb_credential_broker.cjs
 *
 * Why: ~/.workbuddy/models.json stores each model apiKey as an encrypted
 * envelope ({"$wbEncrypted":1,"envelope":"..."}). Python must not see or
 * persist the plaintext key. This helper uses WorkBuddy's official runtime
 * pieces to resolve the credential at rest in memory:
 *   1) process._linkedBinding('electron_browser_workbuddy_storage').loggerGet()
 *      returns the signed build payload containing the at-rest secret.
 *   2) app.asar/main/credential-protection.js configures its official codec.
 *   3) ModelsJsonStorage reads models.json with scope:'user' and decrypts
 *      apiKey in memory.
 * The key only lives in this process memory and is used for one outbound
 * HTTP request. It is never written to disk or included in any output.
 *
 * Protocol: one JSON object on stdin, one JSON object on stdout.
 * In : {"model": "<id>", "messages": [...], "max_tokens": 800,
 *       "temperature": 0.0, "timeout_ms": 120000}
 * Out: {"ok": true, "status": 200, "content": "...", "usage": {...},
 *       "finish_reason": "stop", "error": null}
 */
'use strict';
const fs = require('fs');
const os = require('os');
const path = require('path');

function findInstall() {
  const envRoot = process.env.WORKBUDDY_INSTALL_ROOT || process.env.WORKBUDDY_HOME;
  if (envRoot) {
    const asar = path.join(envRoot, 'resources', 'app.asar');
    if (fs.existsSync(asar)) return { root: envRoot, asar };
  }
  const roots = [
    'D:/WorkBuddy',
    'C:/Program Files/WorkBuddy',
    path.join(os.homedir(), 'AppData', 'Local', 'Programs', 'WorkBuddy'),
  ];
  for (const r of roots) {
    const versions = path.join(r, 'versions');
    if (!fs.existsSync(versions)) continue;
    const dirs = fs.readdirSync(versions).filter(d => /^\d/.test(d)).sort().reverse();
    for (const d of dirs) {
      const root = path.join(versions, d);
      const asar = path.join(root, 'resources', 'app.asar');
      if (fs.existsSync(asar)) return { root, asar };
    }
  }
  throw new Error('WorkBuddy install not found');
}

function findConfigDir(hint) {
  const candidates = [
    hint,
    process.env.WORKBUDDY_CONFIG_DIR,
    process.env.USERPROFILE ? path.join(process.env.USERPROFILE, '.workbuddy') : null,
    os.homedir() ? path.join(os.homedir(), '.workbuddy') : null,
  ].filter(Boolean);
  for (const c of candidates) {
    if (fs.existsSync(path.join(c, 'models.json'))) return c;
  }
  throw new Error('WorkBuddy models.json not found');
}

async function resolveModels(configDirHint) {
  const { asar } = findInstall();
  const cp = require(asar + '/main/credential-protection.js');
  // Trigger lazy module initialization inside the official bundle.
  cp.C();
  cp.a();
  const binding = process._linkedBinding('electron_browser_workbuddy_storage');
  const raw = binding.loggerGet();
  const cap = cp.B(raw);
  if (!cap || !cap.symmetric || cap.symmetric.status !== 'available') {
    throw new Error('official at-rest build key unavailable');
  }
  const configured = cp._({ policy: 'files', symmetricKey: cap.symmetric.value });
  if (!configured) throw new Error('credential protection configure failed');
  const st = cp.x();
  if (!st || st.status !== 'ready') throw new Error('credential protection not ready');
  const configDir = findConfigDir(configDirHint);
  const storage = new cp.i({ filePath: path.join(configDir, 'models.json'), scope: 'user' });
  const data = await storage.read();
  const models = Array.isArray(data) ? data : (data && data.models) || [];
  return { cp, models };
}

async function postJson(url, apiKey, body, timeoutMs) {
  const ctl = new AbortController();
  const timer = setTimeout(() => ctl.abort(), timeoutMs);
  try {
    const resp = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Authorization': 'Bearer ' + apiKey },
      body: JSON.stringify(body),
      signal: ctl.signal,
    });
    const text = await resp.text();
    let data = null;
    try { data = JSON.parse(text); } catch (e) { /* non-json */ }
    return { status: resp.status, ok: resp.ok, text, data };
  } finally {
    clearTimeout(timer);
  }
}

async function main() {
  let rawIn = '';
  process.stdin.setEncoding('utf8');
  for await (const chunk of process.stdin) rawIn += chunk;
  const out = { ok: false, status: 0, content: null, usage: null, finish_reason: null, error: null };
  let cp = null;
  try {
    const req = JSON.parse(rawIn);
    const resolved = await resolveModels(req.config_dir || '');
    cp = resolved.cp;
    const models = resolved.models;
    const cfg = models.find(m => m && m.id === req.model);
    if (!cfg) throw new Error('model id not found in official models.json: ' + req.model);
    const apiKey = cfg.apiKey;
    if (typeof apiKey !== 'string' || !apiKey.trim()) {
      throw new Error('resolved apiKey is empty for model ' + req.model);
    }
    let url = String(cfg.url || '').replace(/\/+$/, '');
    if (!url) {
      const b = Array.isArray(cfg.backup_endpoints) ? cfg.backup_endpoints[0] : null;
      if (b && b.url) url = String(b.url).replace(/\/+$/, '');
    }
    if (!url) throw new Error('resolved model has no url');
    if (!url.endsWith('/chat/completions')) url += '/chat/completions';
    const body = {
      model: req.model,
      temperature: req.temperature == null ? 0.0 : req.temperature,
      max_tokens: req.max_tokens == null ? 800 : req.max_tokens,
      messages: req.messages,
    };
    const timeoutMs = req.timeout_ms == null ? 120000 : req.timeout_ms;
    let r = await postJson(url, apiKey, body, timeoutMs);
    // Some models (e.g. Kimi K3) only accept temperature=1; retry once with the
    // provider-required value on that specific validation error.
    if (r.status === 400 && /only 1 is allowed for this model/i.test(r.text || '')) {
      body.temperature = 1;
      r = await postJson(url, apiKey, body, timeoutMs);
    }
    out.status = r.status;
    if (!r.ok || !r.data || !Array.isArray(r.data.choices) || !r.data.choices[0]) {
      out.error = 'HTTP ' + r.status + ': ' + String(r.text || '').slice(0, 300);
    } else {
      const choice = r.data.choices[0];
      const msg = choice.message || {};
      out.ok = true;
      out.content = msg.content || '';
      out.finish_reason = choice.finish_reason || null;
      out.usage = r.data.usage || null;
    }
  } catch (e) {
    out.error = String((e && e.message) || e);
  } finally {
    try { if (cp && cp.b) cp.b(); } catch (e) { /* ignore */ }
  }
  process.stdout.write(JSON.stringify(out) + '\n');
  process.exit(0);
}
main();
