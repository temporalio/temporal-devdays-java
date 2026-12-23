#!/usr/bin/env node
// ABOUTME: Takes the Track's instruction screenshots from the real Sandbox Image:
// boots it, drives the Lab to each state through panelctl, captures the Lab tab
// (Temporal UI + Control Panel dock) and the editor with headless Chromium, and
// draws numbered highlight boxes on what the learner clicks or looks at.
// Writes instruqt/assets/shots/*.png. Re-run after the panel, the UI or the code
// the screenshots show changes:
//
//   node scenes/screenshots.mjs [image]          (default nexus-java-sandbox:local)
//
// Needs Docker and playwright-chromium. Set PLAYWRIGHT_FROM to a package.json in
// a folder whose node_modules has it (default: the Deck's, decks/java-master).
// Ports 28080 / 28090 on this machine must be free.
import { createRequire } from 'node:module';
import { execFileSync } from 'node:child_process';
import { mkdirSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const WS = resolve(HERE, '..');
const OUT = join(WS, 'instruqt', 'assets', 'shots');
const IMAGE = process.argv[2] || 'nexus-java-sandbox:local';
const NAME = 'nexus-shots';
const LAB = 'http://localhost:28090';
const CODE = 'http://localhost:28080';
const FOLDER = '/root/workshop/nexus-payments-compliance';
const ONLY = process.env.ONLY ? new Set(process.env.ONLY.split(',')) : null;

const require = createRequire(process.env.PLAYWRIGHT_FROM
  || resolve(WS, '..', '..', 'decks', 'java-master', 'package.json'));
const { chromium } = require('playwright-chromium');

const sh = (cmd) => execFileSync('docker', ['exec', NAME, 'bash', '-lc', cmd], { encoding: 'utf8' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function boot() {
  try { execFileSync('docker', ['rm', '-f', NAME], { stdio: 'ignore' }); } catch {}
  execFileSync('docker', ['run', '-d', '--rm', '--name', NAME, '-p', '28090:8090', '-p', '28080:8080',
    '-v', `${join(WS, 'instruqt')}:/opt/track:ro`, IMAGE, 'sleep', 'infinity'], { stdio: 'ignore' });
  sh('mkdir -p /opt/instruqt/bootstrap && touch /opt/instruqt/bootstrap/host-bootstrap-completed');
  sh('cd /root && bash /opt/track/track_scripts/setup-workshop >/dev/null 2>&1');
}

const COUNT = (status, ns = 'payments-namespace', type = 'PaymentProcessingWorkflow') =>
  `temporal workflow count --namespace ${ns} --query 'WorkflowType="${type}" AND ExecutionStatus="${status}"' | grep -oE "[0-9]+" | head -1`;
async function until(cmd, want, tries = 120) {
  for (let i = 0; i < tries; i++) {
    if (sh(cmd).trim() === want) return;
    await sleep(1000);
  }
  throw new Error(`timed out waiting for: ${cmd} == ${want}`);
}
const runId = (wid, ns = 'payments-namespace') =>
  JSON.parse(sh(`temporal workflow describe --namespace ${ns} -w ${wid} -o json`)).workflowExecutionInfo.execution.runId;
const newest = (prefix, ns = 'payments-namespace') =>
  JSON.parse(sh(`temporal workflow list --namespace ${ns} --limit 30 -o json`))
    .map((w) => w.execution.workflowId).find((id) => id.startsWith(prefix));

// ---------------------------------------------------------------- highlights
// marks: [{ loc, n, pad, note }] — loc is a Playwright locator (main page or the UI
// frame: boundingBox is always in page coordinates). Draws an outline and a
// numbered badge for each, and the note, if any, as a label just right of the
// outline, in the blank space after the code. Then screenshots `clip` (an element locator, a
// {x,y,width,height}, or null for the whole viewport).
async function shot(page, name, marks = [], clip = null, pad = 14) {
  if (ONLY && !ONLY.has(name)) return;
  const boxes = [];
  for (const m of marks) {
    const locs = Array.isArray(m.loc) ? m.loc : [m.loc];
    // noScroll: inside the editor, scrolling one mark into view moves the
    // editor under the marks already measured.
    if (!m.noScroll) await locs[0].scrollIntoViewIfNeeded().catch(() => {});
    await sleep(300);
    const bs = [];
    for (const l of locs) {
      const b = await l.boundingBox();
      if (!b) throw new Error(`${name}: highlight target not visible`);
      bs.push(b);
    }
    const x = Math.min(...bs.map((b) => b.x)), y = Math.min(...bs.map((b) => b.y));
    const r = Math.max(...bs.map((b) => b.x + b.width)), btm = Math.max(...bs.map((b) => b.y + b.height));
    boxes.push({ x, y, width: r - x, height: btm - y, n: m.n, p: m.pad ?? 6, note: m.note });
  }
  const right = await page.evaluate((boxes) => {
    let right = 0;
    for (const b of boxes) {
      const r = document.createElement('div');
      r.className = '__mark';
      Object.assign(r.style, { position: 'fixed', left: `${b.x - b.p}px`, top: `${b.y - b.p}px`,
        width: `${b.width + 2 * b.p}px`, height: `${b.height + 2 * b.p}px`, boxSizing: 'border-box', border: '3px solid #ff5a1f',
        borderRadius: '10px', boxShadow: '0 0 0 4px rgba(255,90,31,.25)', zIndex: 99999, pointerEvents: 'none' });
      if (b.n) {
        const n = document.createElement('div');
        n.textContent = b.n;
        Object.assign(n.style, { position: 'absolute', left: '-15px', top: '-15px', width: '26px', height: '26px',
          borderRadius: '13px', background: '#ff5a1f', color: '#fff', font: '700 15px/26px system-ui',
          textAlign: 'center' });
        r.appendChild(n);
      }
      if (b.note) {
        const t = document.createElement('div');
        t.textContent = b.note;
        Object.assign(t.style, { position: 'absolute', left: 'calc(100% + 14px)', top: '50%',
          transform: 'translateY(-50%)', whiteSpace: 'nowrap', padding: '3px 10px', borderRadius: '6px',
          background: '#ff5a1f', color: '#fff', font: '600 14px/20px system-ui' });
        r.appendChild(t);
      }
      document.body.appendChild(r);
      for (const e of [r, ...r.children]) right = Math.max(right, e.getBoundingClientRect().right);
    }
    return right;
  }, boxes);
  let area;
  if (clip === 'marks') {
    const y = Math.min(...boxes.map((b) => b.y)) - 160, btm = Math.max(...boxes.map((b) => b.y + b.height)) + 90;
    // Wide enough for every note, so none is cut off.
    area = { x: 60, y: Math.max(0, y), width: Math.max(720, right + 24 - 60), height: btm - Math.max(0, y) };
  } else if (clip && typeof clip.boundingBox === 'function') {
    const b = await clip.boundingBox();
    area = { x: Math.max(0, b.x - pad), y: Math.max(0, b.y - pad), width: b.width + 2 * pad, height: b.height + 2 * pad };
  } else area = clip || undefined;
  if (area) {
    const vp = page.viewportSize();
    area.width = Math.min(area.width, vp.width - area.x);
    area.height = Math.min(area.height, vp.height - area.y);
  }
  await page.screenshot({ path: join(OUT, `${name}.png`), clip: area });
  await page.evaluate(() => document.querySelectorAll('.__mark').forEach((e) => e.remove()));
  console.log('wrote', name);
}

// A clip covering the dock: the bottom band of the Lab page.
const dockClip = async (page, width = 720) => {
  const b = await page.locator('nav.dock').boundingBox();
  return { x: 0, y: b.y - 40, width, height: b.height + 52 };
};
const chip = (page, label) => page.locator('#workers .wchip', { hasText: label });

async function ui(page, path) {
  const f = page.frame({ url: /\/ui\// }) || page.frames()[1];
  await f.goto(`${LAB}/ui${path}`);
  await sleep(3500);
  return f;
}

// ---------------------------------------------------------------- the run
mkdirSync(OUT, { recursive: true });
boot();
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 1100 }, deviceScaleFactor: 2 });
try {
  // ---- Challenge 1: the monolith
  sh('panelctl stage /opt/lab/panel/monolith.json');
  await page.goto(`${LAB}/`);
  await sleep(6000);
  await shot(page, 'lab-tour', [
    { loc: page.locator('#send'), n: 1 }, { loc: page.locator('#logsBtn'), n: 2 }]);
  await shot(page, 'monolith-start', [{ loc: chip(page, 'Monolith'), n: 1 }, { loc: page.locator('#send'), n: 2 }],
    await dockClip(page));
  sh('panelctl start payments && panelctl wait payments');
  sh('panelctl send >/dev/null');
  await until(COUNT('Completed'), '3');
  let f = await ui(page, '/namespaces/payments-namespace/workflows');
  const listClip = { x: 60, y: 0, width: 600, height: 640 };
  await shot(page, 'payments-completed', [{ loc: [0, 1, 2].map((i) => f.locator('tbody').getByText('Completed', { exact: true }).nth(i)), n: null, pad: 4 }], listClip);
  await sleep(1500);
  await shot(page, 'monolith-stop', [{ loc: chip(page, 'Monolith'), n: 1 }, { loc: page.locator('#send'), n: 2 }],
    await dockClip(page));
  sh('panelctl stop payments && panelctl send >/dev/null');
  await until(COUNT('Running'), '3');
  f = await ui(page, '/namespaces/payments-namespace/workflows');
  await shot(page, 'payments-running', [{ loc: [0, 1, 2].map((i) => f.locator('tbody').getByText('Running', { exact: true }).nth(i)), n: null, pad: 4 }], listClip);
  const d = newest('payment-TXN-D');
  f = await ui(page, `/namespaces/payments-namespace/workflows/${d}/${runId(d)}/history`);
  await shot(page, 'txn-d-waiting', [{ loc: f.getByText('Workflow Task Scheduled').last(), n: null, pad: 6 }],
    { x: 60, y: 0, width: 720, height: 720 });
  sh('panelctl start payments && panelctl wait payments');
  await until(COUNT('Running'), '0');

  // ---- the editor: the tour and opening each file
  // Headless Chromium does not paint xterm's GPU canvas: use its DOM renderer here.
  sh(`f=/root/.cs-workshop/User/settings.json; jq '. + {"terminal.integrated.gpuAcceleration": "off"}' $f > /tmp/s.json && mv /tmp/s.json $f`);
  const code = await browser.newPage({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 2 });
  await code.goto(`${CODE}/?folder=${FOLDER}`);
  await code.locator('.monaco-workbench').waitFor({ timeout: 120000 });
  await sleep(12000);
  await code.keyboard.press('Escape');
  await shot(code, 'code-tour', [{ loc: code.locator('.explorer-folders-view, .explorer-viewlet').first(), n: 1, pad: 2 }]);
  const files = ['ComplianceNexusService.java', 'ComplianceNexusServiceImpl.java', 'ComplianceWorkerApp.java',
    'PaymentsWorkerApp.java', 'PaymentProcessingWorkflowImpl.java'];
  for (const file of files) {
    await code.keyboard.press('ControlOrMeta+P');
    await sleep(800);
    await code.keyboard.type(file.replace('.java', ''));
    await sleep(2000);
    const pick = code.locator('.quick-input-widget');
    await shot(code, `open-${file.replace('.java', '')}`, [
      { loc: code.locator('.quick-input-widget .monaco-list-row').first(), n: null, pad: 2 }],
      pick, 24);
    await code.keyboard.press('Escape');
  }
  // Challenge 11 reads the Python Worker: open it, sidebar hidden, and mark the
  // names that match the Java contract.
  await code.setViewportSize({ width: 1280, height: 1400 });
  await code.keyboard.press('ControlOrMeta+P');
  await sleep(800);
  await code.keyboard.type('compliance_worker.py');
  await sleep(2000);
  await code.keyboard.press('Enter');
  await code.keyboard.press('ControlOrMeta+B');
  await sleep(3000);
  // A line's outer span is as wide as its text, not the editor.
  const line = (t) => code.locator('.view-line', { hasText: t }).first().locator('> span');
  await shot(code, 'open-compliance_worker', [
    { loc: line('name="ComplianceNexusService"'), n: 1, pad: 3, noScroll: true,
      note: 'Same Service name as the Java contract' },
    { loc: line('name="checkCompliance"'), n: 2, pad: 3, noScroll: true,
      note: 'Same Operation name as the Java contract' },
    { loc: line('task_queue="compliance-risk"'), n: 3, pad: 3, noScroll: true,
      note: 'Same Task Queue, so the Endpoint reaches this Worker' }], 'marks');
  await code.keyboard.press('ControlOrMeta+B');
  await code.setViewportSize({ width: 1280, height: 800 });

  // ---- Challenge 4: the Compliance Worker
  sh('panelctl stage /opt/lab/panel/split.json');
  await page.goto(`${LAB}/`);
  await sleep(5000);
  await shot(page, 'compliance-start', [{ loc: chip(page, 'Compliance'), n: 1 }], await dockClip(page));
  sh('cp -r ' + FOLDER + '/solution/src/. ' + FOLDER + '/exercise/src/');
  sh('panelctl restart payments; panelctl start compliance; panelctl wait payments && panelctl wait compliance');
  await page.locator('#logsBtn').click();
  await sleep(800);
  await page.locator('#logTabs button', { hasText: 'Compliance' }).click();
  await sleep(1500);
  await page.locator('#logsBtn').click();
  f = await ui(page, '/namespaces/compliance-namespace/workers');
  await shot(page, 'compliance-workers', [
    { loc: f.locator('a[href$="/workers"]').first(), n: 1, pad: 4 },
    { loc: f.locator('tbody tr').first(), n: 2, pad: 2 }],
    { x: 0, y: 0, width: 1280, height: 450 });

  // ---- Challenge 5: the Endpoint, created as the Terminal tab would, then seen in the UI
  sh('temporal operator nexus endpoint create --name compliance-endpoint '
    + '--target-namespace compliance-namespace --target-task-queue compliance-risk');
  f = await ui(page, '/nexus');
  await shot(page, 'endpoint-ui', [
    { loc: f.locator('a[href$="/nexus"]').first(), n: 1, pad: 4 },
    { loc: f.getByText('compliance-endpoint', { exact: true }).first(), n: 2, pad: 4 }],
    { x: 0, y: 0, width: 900, height: 500 });

  // ---- Challenge 7: the call goes through Nexus
  sh('panelctl send >/dev/null');
  await until(COUNT('Running'), '0');
  const a = newest('payment-TXN-A');
  f = await ui(page, `/namespaces/payments-namespace/workflows/${a}/${runId(a)}/history`);
  await shot(page, 'txn-a-nexus', [
    { loc: f.getByText('Nexus Operation Scheduled').last(), n: null, pad: 4 },
    { loc: f.getByText('Nexus Operation Completed').last(), n: null, pad: 4 }], 'marks');

  // ---- Challenge 9: Compliance goes down
  await page.goto(`${LAB}/`);
  await sleep(5000);
  await shot(page, 'compliance-stop', [{ loc: chip(page, 'Compliance'), n: 1 }, { loc: page.locator('#send'), n: 2 }],
    await dockClip(page));
  sh('panelctl stop compliance && panelctl send >/dev/null');
  await until(COUNT('Running'), '2');
  await sleep(8000);
  f = await ui(page, '/namespaces/payments-namespace/workflows');
  await shot(page, 'compliance-down', [
    { loc: [0, 1].map((i) => f.locator('tbody').getByText('Running', { exact: true }).nth(i)), n: null, pad: 4 },
    { loc: f.locator('tbody tr').nth(2), n: null, pad: 2 }], listClip);
  sh('panelctl start compliance && panelctl wait compliance');
  await until(COUNT('Running'), '0');

  // ---- Challenge 10: Compliance is failing
  sh('panelctl stage /opt/lab/panel/split-failure.json');
  await page.goto(`${LAB}/`);
  await sleep(5000);
  await page.locator('#conds button').first().click();
  await sleep(800);
  await shot(page, 'failure-rate', [{ loc: page.locator('#conds button').first(), n: 1 },
    { loc: page.locator('#condPop .presets button', { hasText: '80%' }), n: 2 }, { loc: page.locator('#send'), n: 3 }],
    await (async () => {
      const pop = await page.locator('#condPop').boundingBox();
      return { x: 0, y: pop.y - 16, width: 1280, height: 1100 - pop.y + 16 };
    })());
  await page.keyboard.press('Escape');
  sh('panelctl condition compliance 100 && panelctl send >/dev/null');
  await sleep(9000);
  const c = newest('compliance-TXN-A', 'compliance-namespace');
  f = await ui(page, `/namespaces/compliance-namespace/workflows/${c}/${runId(c, 'compliance-namespace')}`);
  await f.getByText('Pending Activities').first().click();
  await sleep(2500);
  await shot(page, 'compliance-retries', [{ loc: f.getByText(/\/ unlimited/i).first(), n: 1, pad: 4 },
    { loc: f.getByText(/Simulated outage/).first(), n: 2, pad: 4 }], 'marks');
  sh('panelctl condition compliance 0');
  await until(COUNT('Running'), '0');

  // ---- Challenge 11 (stretch): Compliance moves to Python
  sh('panelctl stage /opt/lab/panel/split-python.json');
  await page.goto(`${LAB}/`);
  await sleep(5000);
  // By position: "Compliance" also matches the "Compliance · Python" chip.
  const chips = page.locator('#workers .wchip');
  await shot(page, 'python-swap', [{ loc: chips.nth(1), n: 1 }, { loc: chips.nth(2), n: 2 },
    { loc: page.locator('#send'), n: 3 }], await dockClip(page, 1180));
  sh('panelctl stop compliance && panelctl start compliance-python && panelctl wait compliance-python');
  sh('panelctl send >/dev/null');
  await until(COUNT('Running'), '0');
  await page.locator('#logsBtn').click();
  await sleep(800);
  await page.locator('#logTabs button', { hasText: 'Python' }).click();
  await sleep(1500);
  await shot(page, 'python-log', [{ loc: page.locator('#logBody'), n: null, pad: 2 }], page.locator('#logsPop'), 16);
  await page.locator('#logsBtn').click();
  f = await ui(page, '/namespaces/compliance-namespace/workers');
  await shot(page, 'python-workers', [
    { loc: f.locator('tbody tr', { hasText: 'compliance-python' }).first(), n: null, pad: 2 }],
    { x: 0, y: 0, width: 1280, height: 450 });
  // The Python check fails at 100%, is retried in Compliance's Namespace, then recovers at 0%.
  sh('panelctl condition compliance 100 && panelctl send >/dev/null');
  await sleep(9000);
  const pc = newest('compliance-TXN-A', 'compliance-namespace');
  f = await ui(page, `/namespaces/compliance-namespace/workflows/${pc}/${runId(pc, 'compliance-namespace')}`);
  await f.getByText('Pending Activities').first().click();
  await sleep(2500);
  await shot(page, 'python-retries', [
    { loc: f.getByText(/\/ unlimited/i).first(), n: 1, pad: 4, note: 'Retried, with no maximum attempts' },
    { loc: f.getByText(/Simulated outage/).first(), n: 2, pad: 4, note: 'A RuntimeError from the Python Worker' }], 'marks');
  sh('panelctl condition compliance 0');
  await until(COUNT('Running'), '0');
  f = await ui(page, '/namespaces/payments-namespace/workflows');
  await sleep(1500);
  await shot(page, 'python-recovered', [{ loc: [0, 1, 2].map((i) => f.locator('tbody').getByText('Completed', { exact: true }).nth(i)), n: null, pad: 4 }],
    { x: 60, y: 0, width: 600, height: 640 });
} finally {
  await browser.close();
  if (!process.env.KEEP) execFileSync('docker', ['rm', '-f', NAME], { stdio: 'ignore' });
}
