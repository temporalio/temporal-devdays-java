// The Control Panel's dock: Workers, Send, conditions and Worker logs. Polls /api/state.
(() => {
  const $ = (id) => document.getElementById(id);
  const el = (tag, attrs = {}, ...kids) => {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (k === 'class') n.className = v;
      else if (k.startsWith('on')) n.addEventListener(k.slice(2), v);
      else if (v !== false && v != null) n.setAttribute(k, v === true ? '' : v);
    }
    for (const k of kids.flat()) if (k != null) n.append(k.nodeType ? k : document.createTextNode(k));
    return n;
  };
  const api = async (path, body) => {
    const r = await fetch(path, body === undefined ? {} : {
      method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) });
    const text = await r.text();
    const data = r.headers.get('content-type')?.includes('json') ? JSON.parse(text || '{}') : text;
    if (!r.ok) throw new Error(data.error || text || r.statusText);
    return data;
  };

  let toastTimer;
  const toast = (html, ms = 3500) => {
    const t = $('toast');
    t.innerHTML = html;
    t.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => (t.hidden = true), ms);
  };

  const WORDS = { up: 'running', starting: 'starting…', down: 'stopped', crashed: 'crashed: see logs' };
  let state = null;
  const busy = new Set();

  // ---- the Temporal UI
  let uiLoaded = false;
  const loadUi = (ui) => {
    if (uiLoaded) return;
    uiLoaded = true;
    $('tui').src = '/__start?to=' + encodeURIComponent(ui);
    $('newTab').href = ui;
  };

  // ---- Workers
  const workerChip = (w) => {
    const live = w.state === 'up' || w.state === 'starting';
    return el('button', {
      class: `wchip ${w.state}${busy.has(w.id) ? ' busy' : ''}`, type: 'button',
      title: live ? `Stop the ${w.label} Worker (kills it, as a crash would)` : `Start the ${w.label} Worker`,
      'aria-label': `${w.label} Worker, ${WORDS[w.state]}. ${live ? 'Stop' : 'Start'}`,
      onclick: () => toggleWorker(w, live),
    },
    el('span', { class: 'dot' }),
    el('b', {}, w.label),
    el('span', { class: 'wsub' }, WORDS[w.state]),
    el('span', { class: 'wact' }, live ? 'Stop' : '· Start'));
  };

  const toggleWorker = async (w, live) => {
    if (busy.has(w.id)) return;
    busy.add(w.id);
    render();
    try {
      await api(`/api/workers/${w.id}/${live ? 'stop' : 'start'}`, {});
      toast(live ? `<b>${w.label} Worker stopped.</b> Anything waiting on it waits.`
                 : `<b>${w.label} Worker starting.</b> It compiles first: give it a few seconds.`);
    } catch (e) {
      toast(`Couldn't ${live ? 'stop' : 'start'} ${w.label}: ${e.message}`, 6000);
    } finally {
      busy.delete(w.id);
      refresh();
    }
  };

  const bolt = () => {
    const s = el('span', { 'aria-hidden': 'true', style: 'display:inline-flex' });
    s.innerHTML = '<svg viewBox="0 0 16 16"><path d="M9 1.5L3.5 9h4L7 14.5 12.5 7h-4z"/></svg>';
    return s;
  };

  // ---- conditions: a button with its value; a slider pops up above the dock
  let openCond = null;
  const condButton = (c) => el('button', {
    class: `btn cond${c.value > 0 ? ' hot' : ''}`, type: 'button',
    'aria-expanded': String(openCond === c.id), 'aria-controls': 'condPop',
    onclick: () => { openCond = openCond === c.id ? null : c.id; closeLogs(); render(); },
  },
  bolt(),
  c.label, el('span', { class: 'val' }, `${c.value}%`));

  const renderCondPop = () => {
    const pop = $('condPop');
    const c = state?.conditions.find((x) => x.id === openCond);
    if (!c) { pop.hidden = true; return; }
    if (!pop.hidden && pop.dataset.id === c.id && pop.contains(document.activeElement)) return; // don't fight the slider
    pop.dataset.id = c.id;
    const big = el('div', { class: 'big' }, `${c.value}%`);
    const range = el('input', { type: 'range', min: 0, max: 100, step: 10, value: c.value, 'aria-label': c.label,
      oninput: (e) => (big.textContent = `${e.target.value}%`),
      onchange: (e) => setCond(c, Number(e.target.value)) });
    pop.replaceChildren(
      el('header', { class: 'row between' }, el('h3', {}, c.label), el('span', { class: 'muted' }, 'applies to the next attempt')),
      el('div', { class: 'slider' }, big, range,
        el('div', { class: 'presets' }, [0, 50, 80, 100].map((v) =>
          el('button', { type: 'button', onclick: () => { range.value = v; big.textContent = `${v}%`; setCond(c, v); } }, `${v}%`)))),
      c.help ? el('p', { class: 'muted', style: 'margin:0' }, c.help) : null);
    pop.hidden = false;
  };

  const setCond = async (c, value) => {
    try {
      await api('/api/conditions', { [c.id]: value });
      toast(value > 0 ? `<b>${c.label}: ${value}%.</b> Watch the retries in the Temporal UI.` : `<b>${c.label}: 0%.</b> Back to normal.`);
    } catch (e) {
      toast(`Couldn't set ${c.label}: ${e.message}`, 6000);
    }
    refresh();
  };

  // ---- Send
  $('send').addEventListener('click', async () => {
    const b = $('send');
    b.disabled = true;
    try {
      const r = await api('/api/send', {});
      if (r.failed.length) toast(`Sent ${r.sent.length}; failed: <code>${r.failed.join(' · ')}</code>`, 8000);
      else toast(`Sent <code>${r.sent.join('</code>, <code>')}</code>. They appear in the Temporal UI above.`, 5000);
    } catch (e) {
      toast(`Couldn't send: ${e.message}`, 6000);
    } finally {
      b.disabled = false;
    }
  });

  // ---- Worker logs
  let logId = null;
  let logTimer = null;
  const closeLogs = () => {
    $('logsPop').hidden = true;
    $('logsBtn').setAttribute('aria-expanded', 'false');
    clearInterval(logTimer);
  };
  $('logsBtn').addEventListener('click', () => {
    if (!$('logsPop').hidden) return closeLogs();
    openCond = null;
    render();
    $('logsPop').hidden = false;
    $('logsBtn').setAttribute('aria-expanded', 'true');
    if (!logId || !state.workers.some((w) => w.id === logId)) logId = state.workers[0]?.id;
    renderLogTabs();
    loadLog();
    logTimer = setInterval(loadLog, 1500);
  });
  const renderLogTabs = () => {
    $('logTabs').replaceChildren(...(state?.workers || []).map((w) => el('button', {
      type: 'button', role: 'tab', 'aria-selected': String(w.id === logId),
      onclick: () => { logId = w.id; renderLogTabs(); loadLog(); },
    }, el('span', { class: `dot ${w.state}` }), w.label)));
  };
  const esc = (s) => s.replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' })[c]);
  const paint = (line) => {
    const e = esc(line);
    if (/^── /.test(line)) return `<span class="mark">${e}</span>`;
    if (/ERROR|Exception|FAIL|error:/.test(line)) return `<span class="err">${e}</span>`;
    if (/polling|Nexus/.test(line)) return `<span class="hit">${e}</span>`;
    return e;
  };
  const loadLog = async () => {
    if (!logId) { $('logBody').textContent = 'No Workers in this Challenge yet.'; return; }
    const body = $('logBody');
    const atEnd = body.scrollHeight - body.scrollTop - body.clientHeight < 30;
    try {
      const text = await api(`/api/logs/${logId}`);
      body.innerHTML = text.trim() ? text.split('\n').map(paint).join('\n') : `The ${logId} Worker hasn't written anything yet.`;
    } catch (e) {
      body.textContent = `Couldn't read the log: ${e.message}`;
    }
    if (atEnd) body.scrollTop = body.scrollHeight;
  };

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') { closeLogs(); openCond = null; render(); }
  });

  // ---- render and poll
  const render = () => {
    if (!state) return;
    $('sendGrp').hidden = !state.send;
    $('sendLabel').textContent = state.send || 'Send';
    $('workers').replaceChildren(...state.workers.map(workerChip));
    $('conds').replaceChildren(...state.conditions.map(condButton));
    renderCondPop();
    if (!$('logsPop').hidden) renderLogTabs();
    $('notice').hidden = state.temporal;
  };

  const refresh = async () => {
    try {
      state = await api('/api/state');
      loadUi(state.ui);
      document.title = state.title;
      render();
    } catch {
      $('notice').hidden = false;
    }
  };
  refresh();
  setInterval(refresh, 1500);

})();
