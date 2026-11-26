// Shared by the projects page, the canvas and the viewer: where this copy of the app runs, who does the thinking,
// and where projects are kept.
//
// On your own laptop (python server.py) the server keeps every run on disk and holds the Claude key. The hosted copy
// has no disk and no memory between requests, so there a visitor's key, their runs and the files those runs made all
// stay in their own browser, and each request carries what the server needs for that one slice of work.
const App = (() => {
  const post = (path, body = {}, headers = {}) => fetch(path, { method: 'POST', headers: { 'Content-Type': 'application/json', ...headers }, body: JSON.stringify(body) });

  // ---- where am I: asked once per page. { mode: 'local' | 'hosted', fake, model, plan, providers }
  let asked;
  const config = () => asked ||= fetch('/config').then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }).catch(e => { asked = null; throw e; });

  // ---- who does the thinking: { provider, key, welcomed }, kept in this browser only
  const settings = () => { try { return JSON.parse(localStorage.getItem('crew.settings')) || {}; } catch { return {}; } };
  const keep = patch => { const s = { ...settings(), ...patch }; try { localStorage.setItem('crew.settings', JSON.stringify(s)); } catch { /* private mode: it lasts for this page */ } return s; };
  // The provider a run would use right now, or '' when the visitor still has to choose one or give a key.
  function thinker(cfg, s = settings()) {
    const p = s.provider && (s.provider === 'sample' || cfg.providers[s.provider]) ? s.provider : cfg.providers.claude?.here ? 'claude' : '';
    return p && (p === 'sample' || s.key || cfg.providers[p].here) ? p : '';
  }
  const label = (cfg, p = thinker(cfg)) => p === 'sample' ? 'sample run' : p ? cfg.providers[p].name : 'no model yet';
  // The key goes along only when the visitor chose that provider themselves; a laptop with its own key needs none.
  const headers = (cfg, s = settings()) => s.key && s.provider === thinker(cfg, s) ? { 'X-Api-Key': s.key } : {};

  // ---- the hosted copy's projects: one record per run in IndexedDB. { dir, problem, provider, state, events, files, ended }
  // ponytail: listing reads every record whole. Fine for dozens of runs; split the files out if it ever drags.
  const db = () => new Promise((ok, no) => {
    const r = indexedDB.open('crew', 1);
    r.onupgradeneeded = () => r.result.createObjectStore('runs', { keyPath: 'dir' });
    r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error);
  });
  const tx = async (mode, work) => { const d = await db(); return new Promise((ok, no) => { const t = d.transaction('runs', mode), q = work(t.objectStore('runs')); t.oncomplete = () => ok(q.result); t.onerror = t.onabort = () => no(t.error); }); };
  const runs = { all: () => tx('readonly', s => s.getAll()), get: dir => tx('readonly', s => s.get(dir)), put: run => tx('readwrite', s => s.put(run)), del: dir => tx('readwrite', s => s.delete(dir)) };
  // The same row the local server builds from a run's folder (server.py, projects), built here from a run's events.
  function summary(run) {
    const row = { dir: run.dir, name: '', tagline: '', problem: run.problem || '', brand: '', layout: '', error: '', done: false, launched: false, replay: false,
      resume: !run.ended, live: run.provider !== 'sample', secs: null, inr: null, site: !!run.files?.['index.html'], active: false };
    let taglines = {};
    for (const ev of run.events || []) {
      if (ev.t === 'done' && ev.key === 'cofounder') row.problem = ev.data.problem || row.problem;
      else if (ev.t === 'done' && ev.key === 'namer') taglines = Object.fromEntries(ev.data.options.map(o => [o.name, o.tagline]));
      else if (ev.t === 'answer' && ['name', 'brand', 'look'].includes(ev.ask)) row[ev.ask === 'look' ? 'layout' : ev.ask] = ev.label;
      else if (ev.t === 'error') row.error = ev.message;
      else if (ev.t === 'end') Object.assign(row, { done: true, replay: true, resume: false, launched: ev.launched, secs: ev.stats.secs, inr: ev.stats.inr });
    }
    row.tagline = taglines[row.name] || '';
    return row;
  }

  // ---- projects, wherever they live
  const hosted = cfg => cfg.mode === 'hosted';
  async function list(cfg) {
    if (!hosted(cfg)) { const r = await fetch('/projects'); if (!r.ok) throw new Error(r.status); return r.json(); }
    return { busy: false, projects: (await runs.all()).map(summary).sort((a, b) => b.dir.localeCompare(a.dir)) };
  }
  const url = (cfg, dir, file) => hosted(cfg) ? `/view?dir=${dir}&file=${file}` : `/out/${dir}/${file}`;   // a page a run made, as an address
  const text = async (cfg, dir, file) => hosted(cfg) ? (await runs.get(dir))?.files?.[file] || '' : fetch(`/out/${dir}/${file}`).then(r => r.ok ? r.text() : '');
  // Resolves to '' when it worked, or to why it did not: 'busy' (that run is on the canvas) or 'failed'.
  async function remove(cfg, dir) {
    if (hosted(cfg)) return runs.del(dir).then(() => '', () => 'failed');
    const r = await post('/delete', { dir }).catch(() => null);
    return r?.ok ? '' : r?.status === 409 ? 'busy' : 'failed';
  }
  const two = n => String(n).padStart(2, '0');
  const stamp = (d = new Date()) => `${two(d.getMonth() + 1)}${two(d.getDate())}-${two(d.getHours())}${two(d.getMinutes())}${two(d.getSeconds())}`;   // MMDD-HHMMSS, as the local server names a run

  return { post, config, settings, keep, thinker, label, headers, runs, summary, list, url, text, remove, stamp, hosted };
})();
