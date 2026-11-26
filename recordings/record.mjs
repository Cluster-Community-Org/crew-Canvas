// Records the crew canvas in action: drives the app in a headless Chrome over the DevTools protocol and saves every
// screen frame with its timestamp. No dependencies (Node 22 has fetch and WebSocket built in). ffmpeg turns the frames
// into a video afterwards.
//
//   node record.mjs <frames dir> <base url>
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync, rmSync } from 'node:fs';
import { join } from 'node:path';

const [, , OUT, BASE = 'http://127.0.0.1:8001'] = process.argv;
const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe', PORT = 9333, W = 1280, H = 720;
const PROBLEM = 'The mess queue eats half our lunch break.';   // the problem the offline rehearsal's canned answers are about
const sleep = ms => new Promise(ok => setTimeout(ok, ms));
const profile = join(OUT, '..', 'chrome-profile');
rmSync(OUT, { recursive: true, force: true }); mkdirSync(OUT, { recursive: true });

const chrome = spawn(CHROME, ['--headless=new', `--remote-debugging-port=${PORT}`, `--user-data-dir=${profile}`, `--window-size=${W},${H}`,
  '--hide-scrollbars', '--no-first-run', '--no-default-browser-check', '--force-device-scale-factor=1', 'about:blank'], { stdio: 'ignore' });
let page;
for (let i = 0; i < 50 && !page; i++) { await sleep(200); page = await fetch(`http://127.0.0.1:${PORT}/json`).then(r => r.json()).then(t => t.find(x => x.type === 'page')).catch(() => null); }
if (!page) { chrome.kill(); throw new Error('Chrome did not open its debugging port'); }

const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((ok, no) => { ws.onopen = ok; ws.onerror = no; });
let id = 0, t0 = null; const waiting = new Map(), frames = [];
const send = (method, params = {}) => new Promise((ok, no) => { waiting.set(++id, { ok, no, method }); ws.send(JSON.stringify({ id, method, params })); });
ws.onmessage = m => {
  const d = JSON.parse(m.data);
  if (d.id) { const w = waiting.get(d.id); waiting.delete(d.id); return d.error ? w.no(new Error(`${w.method}: ${d.error.message}`)) : w.ok(d.result); }
  if (d.method !== 'Page.screencastFrame') return;
  const t = d.params.metadata.timestamp; t0 ??= t;
  const file = `f${String(frames.length).padStart(5, '0')}.jpg`;
  writeFileSync(join(OUT, file), Buffer.from(d.params.data, 'base64'));
  frames.push({ file, t: t - t0 });
  send('Page.screencastFrameAck', { sessionId: d.params.sessionId }).catch(() => {});
};
const js = async expr => { const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || 'page error'); return r.result.value; };
const until = async (expr, what, ms = 60000) => { for (const end = Date.now() + ms; Date.now() < end; await sleep(150)) if (await js(expr)) return; throw new Error(`timed out waiting for ${what}`); };

// A pointer the recording can see: headless Chrome draws no cursor of its own.
const POINTER = `addEventListener('DOMContentLoaded', () => {
  const p = document.createElement('div'); p.id = '__ptr';
  p.style.cssText = 'position:fixed;left:0;top:0;z-index:2147483647;width:22px;height:22px;margin:-3px 0 0 -3px;pointer-events:none;transition:transform .08s linear;' +
    'background:url("data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 22 22%27%3E%3Cpath d=%27M3 2v16l4.5-4.2 3.1 6.7 2.6-1.2-3-6.5 5.8-.3z%27 fill=%27%23fff%27 stroke=%27%23000%27 stroke-width=%271.2%27/%3E%3C/svg%3E") no-repeat';
  document.documentElement.append(p);
  const at = JSON.parse(sessionStorage.getItem('__ptr') || '[640,360]'); p.style.transform = 'translate(' + at[0] + 'px,' + at[1] + 'px)';
  addEventListener('mousemove', e => { p.style.transform = 'translate(' + e.clientX + 'px,' + e.clientY + 'px)'; sessionStorage.setItem('__ptr', JSON.stringify([e.clientX, e.clientY])); }, true);
});`;
let mouse = [640, 360];
async function glide(x, y, ms = 450) {   // move the pointer the way a hand does: eased, in small steps
  const [x0, y0] = mouse, n = Math.max(6, Math.round(ms / 16));
  for (let i = 1; i <= n; i++) { const k = 1 - (1 - i / n) ** 3; await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: x0 + (x - x0) * k, y: y0 + (y - y0) * k }); await sleep(ms / n); }
  mouse = [x, y];
}
async function click(selector, what) {
  await until(`!!document.querySelector(${JSON.stringify(selector)})`, what);
  const [x, y] = await js(`(() => { const r = document.querySelector(${JSON.stringify(selector)}).getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; })()`);
  await glide(x, y); await sleep(350);
  for (const type of ['mousePressed', 'mouseReleased']) await send('Input.dispatchMouseEvent', { type, x, y, button: 'left', clickCount: 1 });
}
const step = text => console.log(`${((performance.now() - began) / 1000).toFixed(1)}s  ${text}`);
const began = performance.now();

try {
  await send('Page.enable'); await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false });
  await send('Page.addScriptToEvaluateOnNewDocument', { source: POINTER });
  // Not a first-time visitor: this recording shows a run, not the welcome screen.
  await send('Page.addScriptToEvaluateOnNewDocument', { source: `try { if (!localStorage.getItem('crew.settings')) localStorage.setItem('crew.settings', JSON.stringify({ welcomed: true })); } catch {}` });

  // The video plays on the home page, so it is the run alone: it opens on the empty canvas and ends on the finished kit.
  await send('Page.navigate', { url: BASE + '/canvas' });
  await until(`location.pathname === '/canvas' && !document.querySelector('.c-load') && !!document.querySelector('#problem')`, 'the canvas');
  await send('Page.startScreencast', { format: 'jpeg', quality: 80, maxWidth: W, maxHeight: H, everyNthFrame: 3 });
  step('canvas'); await sleep(1500);
  await click('#problem', 'the problem box'); await sleep(300);
  for (const ch of PROBLEM) { await send('Input.insertText', { text: ch }); await sleep(18 + Math.random() * 30); }
  await sleep(700);
  for (const type of ['keyDown', 'keyUp']) await send('Input.dispatchKeyEvent', { type, key: 'Enter', code: 'Enter', windowsVirtualKeyCode: 13, nativeVirtualKeyCode: 13 });
  step('problem sent');

  // Four picks: Thaali, then Glass and its pane layout, so the video ends on the run's photo standing behind the fluted glass.
  for (const [g, [gate, pick]] of [['name', 0], ['brand', 2], ['look', 2], ['launch', 0]].entries()) {
    // S.calls counts the picks already made and `presenting` is set while a question is up: this is question number g, not a stale one
    await until(`S.calls === ${g} && !!presenting && document.querySelectorAll('[data-pick]').length > ${pick}`, `the ${gate} pick`, 90000);
    step(`asked: ${gate}`); await sleep(gate === 'brand' || gate === 'look' ? 4200 : 2600);   // long enough to see the three options
    await click(`[data-pick="${pick}"]`, `the ${gate} option`);
    step(`picked: ${gate}`);
  }
  await until(`document.querySelector('.c-prompt').classList.contains('ok')`, 'the launch', 60000);
  step('launched'); await sleep(9500);   // the closing shot: the camera lands on the finished kit, then pulls back
  await send('Page.stopScreencast');
  step(`done: ${frames.length} frames`);
} finally {
  // ffmpeg's concat list: each frame is held until the next one arrived, so the video keeps the page's real timing.
  const list = frames.map((f, i) => `file '${f.file}'\nduration ${Math.max((frames[i + 1]?.t ?? f.t + 0.5) - f.t, 0.001).toFixed(4)}`).join('\n');
  writeFileSync(join(OUT, 'frames.txt'), `ffconcat version 1.0\n${list}\nfile '${frames.at(-1)?.file}'\n`);
  ws.close(); chrome.kill();
}
