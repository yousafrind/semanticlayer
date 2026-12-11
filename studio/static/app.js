// Semantic Studio front end: plain JS, hash routes, no build step.
'use strict';

const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const app = $('#app');
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const KIND_LABEL = { table: 'Table', join: 'Join', rule: 'Rule', report: 'Report', metric: 'Metric', template: 'SQL template', query: 'Reference SQL', question: 'Open question', note: 'Note' };
const STAGE_LABEL = { idea: 'Idea', define: 'Define', map: 'Map', check: 'Check', approved: 'Approved', published: 'Published', rejected: 'Rejected' };
const ROLE_LABEL = { contributor: 'Contributor', ba: 'BA', engineer: 'Data engineer', reviewer: 'Department reviewer', lead: 'Lead' };
const STAGE_HINT = {
  idea: 'Anyone raises it. The BA picks it up.',
  define: 'BA writes the business meaning and names the report or Excel that holds the true number.',
  map: 'Data engineer links tables, writes or picks the SQL, runs it for the test month and records the number.',
  check: 'BA (or department reviewer) compares the SQL number with the report number and approves or sends back.',
  approved: 'Lead exports it to Claude, who builds the Datus files.',
  published: 'In the Datus knowledge base.',
  rejected: 'Not pursued; the reason is in the discussion.',
};
const VERDICT_LABEL = { correct: 'Correct', 'needs-fix': 'Needs fix', delete: 'Delete it', question: 'Question' };
// starter diagrams for people who do not know Mermaid: pick one, then edit the words
const DIAGRAMS = {
  'Process flow': 'flowchart LR\n  A[Order booked] --> B{Stock available?}\n  B -- Yes --> C[Loaded on van]\n  B -- No --> D[Order pending]\n  C --> E[Delivered to outlet]',
  'Who does what (sequence)': 'sequenceDiagram\n  participant PreSeller\n  participant Distribution\n  participant Outlet\n  PreSeller->>Outlet: Books order\n  PreSeller->>Distribution: Sends order\n  Distribution->>Outlet: Delivers and invoices',
  'Tables and links (ER)': 'erDiagram\n  OutletSale ||--o{ OutletSaleDetail : "OutletSaleId"\n  RouteMaster ||--o{ OutletSale : "RouteId"',
  'Brainstorm (mind map)': 'mindmap\n  root((Net sales))\n    Gross sale\n    Trade discount\n    Returns\n    Free scheme units',
  'Timeline': 'timeline\n  title Month close\n  Day 1 : Targets loaded\n  Day 2-30 : Daily sales\n  Day 31 : Achievement review',
};
let ME = null, META = null, PEOPLE = [], cy = null;

mermaid.initialize({ startOnLoad: false, securityLevel: 'strict', theme: 'neutral' });

async function api(method, path, body) {
  const r = await fetch(path, { method, headers: body ? { 'Content-Type': 'application/json' } : {}, body: body ? JSON.stringify(body) : undefined });
  if (r.status === 401 && !path.endsWith('/login')) { showLogin(); throw new Error('sign in'); }
  const text = await r.text();
  const data = r.headers.get('content-type')?.includes('json') ? JSON.parse(text) : text;
  if (!r.ok) throw new Error(data.detail || text || r.statusText);
  return data;
}

function toast(msg, bad) {
  const t = $('#toast');
  t.textContent = msg; t.className = bad ? 'bad' : ''; t.hidden = false;
  clearTimeout(toast.h); toast.h = setTimeout(() => (t.hidden = true), 4000);
}

const badge = k => `<span class="kind k-${esc(k)}">${esc(KIND_LABEL[k] || k)}</span>`;
const pill = s => `<span class="status s-${esc(s)}">${esc(STAGE_LABEL[s] || s)}</span>`;
const when = t => esc((t || '').slice(0, 16));
const personName = u => (PEOPLE.find(p => p.username === u) || {}).name || u;
const debounce = (fn, ms) => { let h; return (...a) => { clearTimeout(h); h = setTimeout(() => fn(...a), ms); }; };
const fmt = v => (v === null || v === undefined || v === '') ? '–' : Number(v).toLocaleString();

const diagramPicker = () => `<select class="dpick"><option value="">+ Insert diagram…</option>${Object.keys(DIAGRAMS).map(k => `<option>${esc(k)}</option>`).join('')}</select>`;
function wireDiagramPicker(sel, ta, after) {
  sel.onchange = () => {
    if (!sel.value) return;
    const snip = '\n```mermaid\n' + DIAGRAMS[sel.value] + '\n```\n';
    const at = ta.selectionStart ?? ta.value.length;
    ta.value = ta.value.slice(0, at) + snip + ta.value.slice(at);
    sel.value = ''; ta.focus(); after && after();
  };
}

// ---------------------------------------------------------------- markdown
let mid = 0;
async function renderMd(el, md) {
  // [[Page]] becomes a link, except inside `code` and ``` blocks
  const linked = (md || '').split(/(```[\s\S]*?```|`[^`\n]*`)/).map((part, i) => i % 2 ? part
    : part.replace(/\[\[([^\]]+)\]\]/g, (_, t) => `[${t}](#/find/${encodeURIComponent(t)})`)).join('');
  el.innerHTML = DOMPurify.sanitize(marked.parse(linked));
  for (const code of $$('code.language-mermaid', el)) {
    const box = document.createElement('div');
    box.className = 'mermaid-box';
    code.parentElement.replaceWith(box);
    try { box.innerHTML = (await mermaid.render('m' + (++mid), code.textContent)).svg; }
    catch (e) { box.innerHTML = `<div class="err">Diagram error: ${esc(e.message || e)}</div><pre>${esc(code.textContent)}</pre>`; }
  }
}

// ---------------------------------------------------------------- auth and header
function showLogin() {
  ME = null;
  $('#top').hidden = true;
  app.innerHTML = `<form class="login card" id="lf"><h1>Semantic Studio</h1>
    <p class="muted">Gourmet semantic layer workspace</p>
    <label>Username<input name="username" autofocus required></label>
    <label>Password<input name="password" type="password" required></label>
    <button class="btn primary">Sign in</button><p class="err" id="lerr"></p></form>`;
  $('#lf').onsubmit = async e => {
    e.preventDefault();
    try { await api('POST', '/api/login', Object.fromEntries(new FormData(e.target))); start(); }
    catch (err) { $('#lerr').textContent = err.message; }
  };
}

async function start() {
  try { ME = await api('GET', '/api/me'); [META, PEOPLE] = await Promise.all([api('GET', '/api/meta'), api('GET', '/api/people')]); } catch { return; }
  $('#top').hidden = false;
  $('#nav-users').hidden = !ME.is_admin;
  paintHeader();
  setInterval(refreshMe, 60000);
  route();
}

function paintHeader() {
  $('#who').innerHTML = `<a href="#/me">${esc(ME.name)}</a> <span class="muted small">${esc(ROLE_LABEL[ME.role] || ME.role)}</span>`;
  $('#nav-inbox').innerHTML = `My work${ME.waiting ? ` <span class="count">${ME.waiting}</span>` : ''}${ME.unread ? ` <span class="count bad">${ME.unread}</span>` : ''}`;
}
async function refreshMe() { try { ME = await api('GET', '/api/me'); paintHeader(); } catch { /* signed out */ } }

$('#logout').onclick = async () => { await api('POST', '/api/logout'); showLogin(); };
$('#search').onkeydown = e => { if (e.key === 'Enter') location.hash = '#/?q=' + encodeURIComponent(e.target.value); };

// ---------------------------------------------------------------- router
window.addEventListener('hashchange', route);
function route() {
  if (!ME) return;
  const [path, qs] = (location.hash.slice(1) || '/').split('?');
  const q = new URLSearchParams(qs || '');
  const parts = path.split('/').filter(Boolean);
  $$('[data-nav]').forEach(a => a.classList.toggle('on', a.dataset.nav === (parts[0] || 'explore')));
  if (cy) { cy.destroy(); cy = null; }
  const views = { item: () => viewItem(+parts[1]), new: () => viewNew(q), graph: viewGraph, board: () => viewBoard(q),
    activity: viewActivity, export: viewExport, users: viewUsers, inbox: viewInbox, me: viewMe, guide: viewGuide,
    find: () => find(decodeURIComponent(parts[1])) };
  (views[parts[0]] || (() => viewExplore(q)))().catch(e => toast(e.message, true));
}

async function find(title) {
  try { const r = await api('GET', '/api/resolve?title=' + encodeURIComponent(title)); location.replace('#/item/' + r.id); }
  catch { if (confirm(`No page called "${title}". Create it as a note?`)) location.hash = '#/new?kind=note&title=' + encodeURIComponent(title); else history.back(); }
}

// ---------------------------------------------------------------- explore
async function viewExplore(q) {
  const f = { kind: q.get('kind') || '', status: q.get('status') || '', q: q.get('q') || '', picked: q.get('picked') || '',
    flagged: q.get('flagged') || '', deleted: q.get('deleted') || '', assignee: q.get('assignee') || '' };
  $('#search').value = f.q;
  const qs = new URLSearchParams(Object.entries(f).filter(([, v]) => v)).toString();
  const items = await api('GET', '/api/items?' + qs);
  const link = (k, v) => { const n = new URLSearchParams(qs); v ? n.set(k, v) : n.delete(k); return '#/?' + n; };
  const chips = (k, vals, labels = {}) => [['', 'All'], ...vals.map(v => [v, labels[v] || v])]
    .map(([v, l]) => `<a class="chip ${f[k] === v ? 'on' : ''}" href="${link(k, v)}">${esc(l)}</a>`).join('');
  app.innerHTML = `<div class="explore">
    <aside class="card filters">
      <h3>Type</h3>${chips('kind', Object.keys(META.kinds), KIND_LABEL)}
      <h3>Stage</h3>${chips('status', META.stages, STAGE_LABEL)}
      <h3>Show</h3>
      <a class="chip ${f.assignee ? 'on' : ''}" href="${link('assignee', f.assignee ? '' : ME.username)}">👤 Assigned to me</a>
      <a class="chip ${f.flagged ? 'on' : ''}" href="${link('flagged', f.flagged ? '' : '1')}">⚑ Open flags</a>
      <a class="chip ${f.picked ? 'on' : ''}" href="${link('picked', f.picked ? '' : '1')}">★ Picked for Claude</a>
      <a class="chip ${f.deleted ? 'on' : ''}" href="${link('deleted', f.deleted ? '' : '1')}">🗑 Deleted</a>
    </aside>
    <section class="card list">
      <div class="listhead"><b>${items.length}</b> items${f.q ? ` matching “${esc(f.q)}”` : ''}</div>
      ${items.slice(0, 500).map(row).join('') || '<p class="muted pad">Nothing here yet.</p>'}
    </section></div>`;
}
const row = i => `<a class="row" href="#/item/${i.id}">
  ${badge(i.kind)}<span class="title">${i.picked ? '★ ' : ''}${esc(i.title)}</span>
  ${i.n_flags ? `<span class="flag">⚑ ${i.n_flags}</span>` : ''}${i.n_comments ? `<span class="muted">💬 ${i.n_comments}</span>` : ''}
  ${i.assignee ? `<span class="muted small">👤 ${esc(personName(i.assignee))}</span>` : ''}
  ${pill(i.status)}<span class="muted small">${esc(i.updated_by)} · ${when(i.updated_at)}</span></a>`;

// ---------------------------------------------------------------- item
function nextStage(s) { return { idea: 'define', define: 'map', map: 'check', check: 'approved', approved: 'published', rejected: 'define' }[s] || s; }
function peopleFor(stage) {
  const roles = META.stage_owners[stage] || [];
  return PEOPLE.filter(p => roles.includes(p.role) || p.role === 'lead');
}

async function viewItem(id, editing = false) {
  const it = await api('GET', '/api/items/' + id);
  const keys = [...new Set([...(META.kinds[it.kind] || []), ...Object.keys(it.fields)])];
  const openFlags = it.comments.filter(c => !c.resolved && (c.kind === 'flag' || ['needs-fix', 'delete', 'question'].includes(c.verdict))).length;
  const main = META.stages.filter(s => s !== 'rejected');
  const nxt = nextStage(it.status);
  const ownerText = it.assignee ? personName(it.assignee)
    : ((META.stage_owners[it.status] || []).map(r => 'any ' + ROLE_LABEL[r]).join(' or ') || 'nobody');
  const lastCheck = it.checks[0];
  app.innerHTML = `<div class="item">
    <section class="card main">
      <div class="itemhead">${badge(it.kind)}
        ${editing ? `<input id="e-title" class="title-in" value="${esc(it.title)}">` : `<h1>${esc(it.title)}</h1>`}
      </div>
      <div class="pipeline">${main.map(s => `<span class="stage ${s === it.status ? 'on' : main.indexOf(s) < main.indexOf(it.status) ? 'done' : ''}" title="${esc(STAGE_HINT[s])}">${STAGE_LABEL[s]}</span>`).join('<span class="arrow">›</span>')}
        ${it.status === 'rejected' ? pill('rejected') : ''}</div>
      <div class="waiting"><b>Waiting on:</b> ${esc(ownerText)} <span class="muted small">· ${esc(STAGE_HINT[it.status])}</span></div>
      ${it.warnings.map(w => `<div class="warn">⚠ ${esc(w)}</div>`).join('')}
      <form class="handoff" id="hf">
        <select name="stage">${META.stages.map(s => `<option value="${s}" ${s === nxt ? 'selected' : ''}>${s === it.status ? '(stay) ' : ''}${STAGE_LABEL[s]}</option>`).join('')}</select>
        <select name="assignee"></select>
        <input name="note" placeholder="Note for the next person (required when sending back) — @name to mention">
        <button class="btn primary">Move</button>
      </form>
      <div class="toolbar">
        <button class="btn ${it.picked ? 'on' : ''}" id="pick">${it.picked ? '★ Picked for Claude' : '☆ Pick for Claude'}</button>
        ${editing ? `<button class="btn primary" id="save">Save</button><button class="btn" id="cancel">Cancel</button>`
                  : `<button class="btn" id="edit">Edit</button>`}
        <button class="btn" id="hist">History</button>
        ${it.deleted ? `<button class="btn" id="undel">Restore</button><span class="flag">Deleted</span>` : `<button class="btn danger" id="del">Delete</button>`}
        <span class="muted small">edited by ${esc(it.updated_by)} · ${when(it.updated_at)}${it.approved_by ? ` · approved by ${esc(personName(it.approved_by))}` : ''}</span>
      </div>
      <div class="fields" id="fields">${keys.map(k => editing
        ? `<label>${esc(k)}<input data-k="${esc(k)}" value="${esc(it.fields[k] ?? '')}"></label>`
        : (it.fields[k] !== undefined && it.fields[k] !== '' ? `<div><span class="muted">${esc(k)}</span><b>${esc(it.fields[k])}</b></div>` : '')).join('')}
        ${editing ? `<button class="btn link" id="addf">+ field</button>` : ''}</div>
      ${editing ? `<div class="editor"><textarea id="e-body" spellcheck="true">${esc(it.body)}</textarea><div class="md preview" id="pv"></div></div>
        <p class="muted small">${diagramPicker()} Markdown. <code>[[Page title]]</code> links pages; a <code>\`\`\`mermaid</code> block draws a diagram.</p>`
        : `<div class="md" id="body"></div>`}
      <details class="checks" ${it.checks.length || ['map', 'check'].includes(it.status) ? 'open' : ''}>
        <summary><b>Number checks</b> ${lastCheck ? `<span class="res r-${esc(lastCheck.result)}">${lastCheck.result === 'match' ? '✓ match' : lastCheck.result === 'mismatch' ? '✗ mismatch' : '… incomplete'}</span>` : '<span class="muted small">none yet</span>'}</summary>
        <p class="muted small">Does the SQL give the same number as the report people trust? Record both for one test month.
          Tolerance = how far apart they may be and still count as a match (1% lets 41.2M vs 40.9M pass).</p>
        ${it.checks.length ? `<table class="ctable"><tr><th>Month</th><th>Report value</th><th>Source</th><th>SQL value</th><th>Apart</th><th>Tolerance</th><th>Result</th><th>By</th></tr>
          ${it.checks.map(k => `<tr>
            <td>${esc(k.test_month)}</td>
            <td>${k.report_value === null ? `<input class="fill" data-cid="${k.id}" data-f="report_value" placeholder="report value">` : fmt(k.report_value)}</td>
            <td>${esc(k.report_source || '')}</td>
            <td>${k.sql_value === null ? `<input class="fill" data-cid="${k.id}" data-f="sql_value" placeholder="SQL value">` : fmt(k.sql_value)}${k.sql_text ? ` <details class="sql"><summary>SQL</summary><pre>${esc(k.sql_text)}</pre></details>` : ''}</td>
            <td>${k.diff_pct === null ? '' : k.diff_pct.toFixed(2) + '%'}</td><td>${k.tolerance_pct}%</td>
            <td><span class="res r-${esc(k.result)}">${esc(k.result)}</span></td>
            <td class="small">${esc(personName(k.user))}${k.sql_by && k.sql_by !== k.user ? ' / ' + esc(personName(k.sql_by)) : ''}</td></tr>`).join('')}</table>` : ''}
        <form id="ckf" class="ckform">
          <label>Test month<input name="test_month" type="month" required value="${esc(lastCheck?.test_month || '')}"></label>
          <label>Report value<input name="report_value" placeholder="e.g. 41,200,000"></label>
          <label>Report / Excel it comes from<input name="report_source" placeholder="e.g. MIS Excel Nov"></label>
          <label>SQL value<input name="sql_value" placeholder="number the SQL returned"></label>
          <label>Tolerance %<input name="tolerance_pct" type="number" step="0.1" min="0" value="1"></label>
          <label class="wide">SQL used (optional)<textarea name="sql_text" rows="3"></textarea></label>
          <button class="btn">Record check</button>
        </form>
      </details>
      <div id="history"></div>
    </section>
    <aside class="side">
      <section class="card"><h3>Discussion ${openFlags ? `<span class="flag">⚑ ${openFlags} open</span>` : ''}</h3>
        <div class="verdicts">${META.verdicts.map(v => `<button class="btn v-${v}" data-v="${v}">${VERDICT_LABEL[v]}</button>`).join('')}</div>
        <textarea id="ctext" placeholder="Comment… use @name to notify someone"></textarea>
        <div class="row-btns"><button class="btn" id="comment">Comment</button><button class="btn danger" id="flag">⚑ Flag</button></div>
        <div class="comments">${it.comments.slice().reverse().map(c => `<div class="comment ${c.resolved ? 'resolved' : ''} ${c.kind === 'handoff' ? 'handoff' : ''}">
          <div><b>${esc(personName(c.user))}</b> ${c.kind === 'flag' ? '<span class="flag">⚑ flag</span>' : ''}${c.kind === 'handoff' ? '<span class="muted">➜</span>' : ''}${c.verdict ? `<span class="verdict v-${esc(c.verdict)}">${esc(VERDICT_LABEL[c.verdict])}</span>` : ''}
          <span class="muted small">${when(c.at)}</span>
          ${c.kind !== 'handoff' ? `<button class="btn link small" data-res="${c.id}" data-to="${c.resolved ? 0 : 1}">${c.resolved ? 'reopen' : 'resolve'}</button>` : ''}</div>
          <div>${esc(c.text).replace(/@([\w.-]+)/g, '<b>@$1</b>')}</div></div>`).join('') || '<p class="muted">No discussion yet.</p>'}</div>
      </section>
      <section class="card"><h3>Linked from</h3>${it.backlinks.map(b => `<a class="row" href="#/item/${b.id}">${badge(b.kind)}<span class="title">${esc(b.title)}</span></a>`).join('') || '<p class="muted">Nothing links here.</p>'}</section>
    </aside></div>`;

  // handoff: the person list follows the chosen stage
  const hf = $('#hf');
  const fillPeople = () => {
    const st = hf.stage.value, roles = (META.stage_owners[st] || []).map(r => ROLE_LABEL[r]).join(' / ');
    hf.assignee.innerHTML = `<option value="">${roles ? 'Any ' + esc(roles) : 'Nobody in particular'}</option>` +
      peopleFor(st).map(p => `<option value="${esc(p.username)}" ${p.username === it.assignee && st === it.status ? 'selected' : ''}>${esc(p.name)} (${esc(ROLE_LABEL[p.role])})</option>`).join('');
  };
  hf.stage.onchange = fillPeople; fillPeople();
  hf.onsubmit = async e => {
    e.preventDefault();
    try {
      const r = await api('POST', `/api/items/${id}/move`, Object.fromEntries(new FormData(hf)));
      toast(r.warnings.length ? 'Moved — ' + r.warnings.join('; ') : 'Moved to ' + STAGE_LABEL[hf.stage.value], r.warnings.length > 0);
      refreshMe(); viewItem(id);
    } catch (err) { toast(err.message, true); }
  };

  const put = body => api('PUT', '/api/items/' + id, { base_updated_at: it.updated_at, ...body });
  $('#pick').onclick = async () => { await put({ picked: it.picked ? 0 : 1 }); viewItem(id, editing); };
  $('#hist').onclick = () => showHistory(id);
  if (it.deleted) $('#undel').onclick = async () => { await api('POST', `/api/items/${id}/restore`); viewItem(id); };
  else $('#del').onclick = async () => { if (confirm('Delete this item? It can be restored from Deleted.')) { await api('DELETE', '/api/items/' + id); toast('Deleted'); viewItem(id); } };

  $('#ckf').onsubmit = async e => {
    e.preventDefault();
    try { const k = await api('POST', `/api/items/${id}/checks`, Object.fromEntries(new FormData(e.target))); toast('Check: ' + k.result, k.result === 'mismatch'); viewItem(id, editing); }
    catch (err) { toast(err.message, true); }
  };
  $$('input.fill').forEach(inp => (inp.onkeydown = async e => {
    if (e.key !== 'Enter') return;
    try { const k = await api('PUT', '/api/checks/' + inp.dataset.cid, { [inp.dataset.f]: inp.value }); toast('Check: ' + k.result, k.result === 'mismatch'); viewItem(id, editing); }
    catch (err) { toast(err.message, true); }
  }));

  if (editing) {
    const ta = $('#e-body'), pv = $('#pv');
    const preview = debounce(() => renderMd(pv, ta.value), 400);
    ta.oninput = preview; preview();
    wireDiagramPicker($('.dpick'), ta, preview);
    $('#addf').onclick = () => { const k = prompt('Field name'); if (k) $('#addf').insertAdjacentHTML('beforebegin', `<label>${esc(k)}<input data-k="${esc(k)}"></label>`); };
    $('#cancel').onclick = () => viewItem(id);
    $('#save').onclick = async () => {
      const fields = {};
      $$('#fields input[data-k]').forEach(i => { const v = i.value.trim(); if (v !== '') fields[i.dataset.k] = /^\d+$/.test(v) ? +v : v; });
      try { await put({ title: $('#e-title').value, body: ta.value, fields }); toast('Saved'); viewItem(id); }
      catch (e) { toast(e.message, true); }
    };
  } else {
    $('#edit').onclick = () => viewItem(id, true);
    renderMd($('#body'), it.body || '*No content yet. Click Edit to add some.*');
  }
  const send = async (kind, verdict) => {
    try { await api('POST', `/api/items/${id}/comments`, { kind, verdict, text: $('#ctext').value }); viewItem(id, editing); }
    catch (e) { toast(e.message, true); }
  };
  $('#comment').onclick = () => send('comment');
  $('#flag').onclick = () => send('flag');
  $$('[data-v]').forEach(b => (b.onclick = () => send('verdict', b.dataset.v)));
  $$('[data-res]').forEach(b => (b.onclick = async () => { await api('PUT', '/api/comments/' + b.dataset.res, { resolved: +b.dataset.to }); viewItem(id, editing); }));
}

async function showHistory(id) {
  const revs = await api('GET', `/api/items/${id}/revisions`);
  $('#history').innerHTML = `<h3>History</h3>` + revs.map((r, i) => `<details class="rev"><summary>${when(r.at)} · <b>${esc(personName(r.user))}</b>
    ${i === 0 ? '<span class="muted">(current)</span>' : `<button class="btn small" data-rev="${r.id}">Restore this version</button>`}</summary>
    <pre class="diff">${esc(r.diff).replace(/^(\+.*)$/gm, '<ins>$1</ins>').replace(/^(-.*)$/gm, '<del>$1</del>')}</pre></details>`).join('');
  $$('[data-rev]').forEach(b => (b.onclick = async e => { e.preventDefault(); await api('POST', `/api/items/${id}/revisions/${b.dataset.rev}/restore`); toast('Restored'); viewItem(id); }));
  $('#history').scrollIntoView({ behavior: 'smooth' });
}

// ---------------------------------------------------------------- new
async function viewNew(q) {
  const kind = q.get('kind') || 'note';
  app.innerHTML = `<form class="card newform" id="nf"><h2>New item</h2>
    <p class="muted">It starts as an <b>Idea</b> and goes to the BA, unless you pick another stage.</p>
    <label>Type<select name="kind">${Object.keys(META.kinds).map(k => `<option value="${k}" ${k === kind ? 'selected' : ''}>${KIND_LABEL[k]}</option>`).join('')}</select></label>
    <label>Title<input name="title" required value="${esc(q.get('title') || '')}" autofocus></label>
    <label>Content (Markdown, optional)<textarea name="body" rows="8" placeholder="Idea, rule, question, diagram…"></textarea></label>
    <p>${diagramPicker()}</p>
    <label>Start at stage<select name="status">${META.stages.slice(0, 4).map(s => `<option value="${s}">${STAGE_LABEL[s]}</option>`).join('')}</select></label>
    <button class="btn primary">Create</button></form>`;
  wireDiagramPicker($('.dpick'), $('#nf textarea'));
  $('#nf').onsubmit = async e => {
    e.preventDefault();
    const r = await api('POST', '/api/items', Object.fromEntries(new FormData(e.target)));
    location.hash = '#/item/' + r.id;
  };
}

// ---------------------------------------------------------------- my work / inbox
async function viewInbox() {
  const { notifications, waiting } = await api('GET', '/api/inbox');
  app.innerHTML = `<div class="inbox">
    <section class="card list"><div class="listhead"><b>Waiting for you</b> <span class="muted">(${waiting.length}) — items assigned to you, or at a stage your role owns</span></div>
      ${waiting.map(i => `<a class="row" href="#/item/${i.id}">${badge(i.kind)}<span class="title">${esc(i.title)}</span>${i.assignee ? '<span class="muted small">👤 you</span>' : ''}${pill(i.status)}<span class="muted small">${when(i.updated_at)}</span></a>`).join('')
        || '<p class="muted pad">Nothing waiting. 🎉</p>'}</section>
    <section class="card list"><div class="listhead"><b>Notifications</b> <button class="btn small" id="readall">Mark all read</button></div>
      ${notifications.map(n => `<a class="row ${n.read ? '' : 'unread'}" href="${n.item_id ? '#/item/' + n.item_id : '#/inbox'}" data-nid="${n.id}">
        <span class="title">${esc(n.text)}</span><span class="muted small">${when(n.at)}</span></a>`).join('') || '<p class="muted pad">No notifications.</p>'}</section></div>`;
  $('#readall').onclick = async () => { await api('POST', '/api/inbox/read', {}); refreshMe(); viewInbox(); };
  $$('[data-nid]').forEach(a => (a.onclick = () => api('POST', '/api/inbox/read', { ids: [+a.dataset.nid] }).then(refreshMe)));
}

// ---------------------------------------------------------------- profile
async function viewMe() {
  app.innerHTML = `<form class="card newform" id="mf"><h2>My profile</h2>
    <p class="muted">Role: <b>${esc(ROLE_LABEL[ME.role] || ME.role)}</b> (a lead can change it)</p>
    <label>Name<input name="name" value="${esc(ME.name)}"></label>
    <label>Email<input name="email" type="email" value="${esc(ME.email || '')}" placeholder="for notifications"></label>
    <label>Email me<select name="notify">
      <option value="instant" ${ME.notify === 'instant' ? 'selected' : ''}>Instantly, for each thing that needs me</option>
      <option value="digest" ${ME.notify === 'digest' ? 'selected' : ''}>Once a day: a digest of what is waiting for me</option>
      <option value="none" ${ME.notify === 'none' ? 'selected' : ''}>Never (I check My work in the studio)</option></select></label>
    <h3>Change password</h3>
    <label>Current password<input name="old_password" type="password"></label>
    <label>New password (8+)<input name="new_password" type="password" minlength="8"></label>
    <button class="btn primary">Save</button></form>`;
  $('#mf').onsubmit = async e => {
    e.preventDefault();
    try { ME = await api('PUT', '/api/me', Object.fromEntries(new FormData(e.target))); paintHeader(); toast('Saved'); viewMe(); }
    catch (err) { toast(err.message, true); }
  };
}

// ---------------------------------------------------------------- guide
async function viewGuide() {
  app.innerHTML = `<section class="card guide md" id="g"></section>`;
  renderMd($('#g'), `# How we work in Semantic Studio

Every definition moves through the same stages. Each stage has an owner; **Move** hands it to the next one and notifies them.

\`\`\`mermaid
flowchart LR
  I[Idea<br/>anyone] --> D[Define<br/>BA] --> M[Map<br/>Data engineer] --> C[Check<br/>BA / reviewer] --> A[Approved<br/>Lead] --> P[Published<br/>in Datus]
  C -- numbers don't match --> M
  M -- meaning unclear --> D
\`\`\`

| You are | You mostly | Where to start |
|---|---|---|
| **Anyone** (contributor) | add ideas, questions, flows; comment and flag | **+ New**, or the Idea column on the **Pipeline** |
| **BA** | write the business meaning; name the report or Excel with the true number; check numbers; approve | **My work** |
| **Data engineer** | link tables and joins; write or pick the SQL; run it for the test month; record the SQL value | **My work**, **Graph** |
| **Department reviewer** | confirm the definition fits your area during Check | **My work**, @mentions |
| **Lead** | manage people; export approved items to Claude; mark them Published | **Export**, **Users** |

**A number check** records, for one test month, the value from the report people trust and the value the SQL returns.
If they are within the tolerance (1% by default) it is a **match**. Approval is never blocked, but the studio warns when
an item is approved without a matching check, by someone who is not a BA, or by the person who ran the SQL.

**Tips:** \`@name\` in a comment or a Move note notifies that person · \`[[Page title]]\` links pages ·
**+ Insert diagram** gives a starter flow, mind map or timeline · every save is kept in **History**.`);
}

// ---------------------------------------------------------------- graph
async function viewGraph() {
  const g = await api('GET', '/api/graph');
  app.innerHTML = `<div class="graphwrap">
    <div class="card graphbar">
      <input id="gq" placeholder="Find table…">
      <label>Min reports <input id="gmin" type="range" min="0" max="60" value="0"><span id="gminv">0</span></label>
      <select id="glayout"><option value="cose">Force</option><option value="concentric">Concentric</option><option value="breadthfirst">Tree</option><option value="circle">Circle</option></select>
      <button class="btn" id="gall">Show all</button>
      <span class="muted small">${g.nodes.length} tables · ${g.edges.length} joins. Green = approved. Click a table to focus; double-click to open.</span>
    </div>
    <div id="cy" class="card"></div><aside id="gside" class="card" hidden></aside></div>`;
  const maxR = Math.max(...g.nodes.map(n => n.reports), 1);
  cy = cytoscape({
    container: $('#cy'),
    elements: [...g.nodes.map(n => ({ data: { id: 'n' + n.id, iid: n.id, label: n.title, reports: n.reports, status: n.status } })),
      ...g.edges.map(e => ({ data: { id: 'e' + e.id, iid: e.id, source: 'n' + e.source, target: 'n' + e.target, label: e.label, reports: e.reports, status: e.status } }))],
    style: [
      { selector: 'node', style: { label: 'data(label)', 'font-size': 10, 'text-valign': 'bottom', 'text-margin-y': 3, 'background-color': '#4f6bed',
        width: n => 10 + 40 * Math.sqrt(n.data('reports') / maxR), height: n => 10 + 40 * Math.sqrt(n.data('reports') / maxR) } },
      { selector: 'node[status = "approved"], node[status = "published"]', style: { 'background-color': '#1a9e5c' } },
      { selector: 'node[status = "rejected"]', style: { 'background-color': '#c23b3b' } },
      { selector: 'edge', style: { width: e => 1 + Math.min(e.data('reports'), 60) / 12, 'line-color': '#b9c2d6', 'curve-style': 'bezier',
        'target-arrow-shape': 'triangle', 'target-arrow-color': '#b9c2d6', 'arrow-scale': 0.7 } },
      { selector: 'edge[status = "approved"], edge[status = "published"]', style: { 'line-color': '#7cc9a2', 'target-arrow-color': '#7cc9a2' } },
      { selector: 'edge.show', style: { label: 'data(label)', 'font-size': 8, 'text-rotation': 'autorotate', color: '#333' } },
      { selector: '.faded', style: { opacity: 0.08 } },
      { selector: '.hit', style: { 'border-width': 3, 'border-color': '#f0a020' } },
    ],
    layout: { name: 'cose', animate: false, nodeRepulsion: 9000, idealEdgeLength: 90 },
    wheelSensitivity: 0.3,
  });
  const focus = n => {
    const hood = n.closedNeighborhood();
    cy.elements().addClass('faded'); hood.removeClass('faded'); cy.edges().removeClass('show'); hood.edges().addClass('show');
    cy.animate({ fit: { eles: hood, padding: 60 } }, { duration: 300 });
    const side = $('#gside'); side.hidden = false;
    side.innerHTML = `<h3>${esc(n.data('label'))}</h3><p class="muted">${n.data('reports')} reports · ${pill(n.data('status'))}</p>
      <a class="btn primary" href="#/item/${n.data('iid')}">Open table</a><h3>Joins</h3>` +
      n.connectedEdges().map(e => `<a class="row" href="#/item/${e.data('iid')}"><span class="title small">${esc(cy.$id(e.data('source')).data('label'))} → ${esc(cy.$id(e.data('target')).data('label'))}<br><span class="muted">${esc(e.data('label'))} · ${e.data('reports')} reports · ${esc(STAGE_LABEL[e.data('status')])}</span></span></a>`).join('');
  };
  cy.on('tap', 'node', e => focus(e.target));
  cy.on('dbltap', 'node', e => (location.hash = '#/item/' + e.target.data('iid')));
  cy.on('tap', 'edge', e => (location.hash = '#/item/' + e.target.data('iid')));
  $('#gall').onclick = () => { cy.elements().removeClass('faded hit show'); $('#gside').hidden = true; cy.fit(); };
  $('#gq').oninput = debounce(e => {
    cy.nodes().removeClass('hit'); const v = e.target.value.toLowerCase(); if (!v) return;
    const exact = cy.nodes().filter(n => n.data('label').toLowerCase() === v);
    const hits = exact.length ? exact : cy.nodes().filter(n => n.data('label').toLowerCase().includes(v)); hits.addClass('hit');
    if (hits.length === 1) focus(hits[0]); else if (hits.length) cy.animate({ fit: { eles: hits, padding: 80 } });
  }, 300);
  $('#gmin').oninput = e => { $('#gminv').textContent = e.target.value; cy.nodes().forEach(n => n.style('display', n.data('reports') >= +e.target.value ? 'element' : 'none')); };
  $('#glayout').onchange = e => cy.layout({ name: e.target.value, animate: true, padding: 30 }).run();
}

// ---------------------------------------------------------------- board
async function viewBoard(q) {
  const kind = q.get('kind') ?? '';
  const mine = q.get('mine') === '1';
  let items = await api('GET', '/api/items?' + (kind ? 'kind=' + kind : ''));
  if (mine) items = items.filter(i => i.assignee === ME.username || i.created_by === ME.username);
  const per = 100;
  app.innerHTML = `<div class="boardhead card"><b>Pipeline</b>
    <select id="bkind"><option value="">All types</option>${Object.keys(META.kinds).map(k => `<option value="${k}" ${k === kind ? 'selected' : ''}>${KIND_LABEL[k]}s</option>`).join('')}</select>
    <label><input type="checkbox" id="bmine" ${mine ? 'checked' : ''}> Only mine</label>
    <span class="muted small">Drag a card to another column to move it (the new owner is notified). Use the item page to add a note or pick a person.</span></div>
    <div class="board">${META.stages.map(s => { const col = items.filter(i => i.status === s); return `<div class="col" data-s="${s}">
      <h3 title="${esc(STAGE_HINT[s])}">${pill(s)} <span class="muted">${col.length}</span></h3>
      ${s === 'idea' ? `<form class="quick" data-quick><input placeholder="+ New idea… (Enter)"></form>` : ''}
      ${col.slice(0, per).map(i => `<a class="bcard" draggable="true" data-id="${i.id}" href="#/item/${i.id}">
        ${badge(i.kind)} ${i.n_flags ? `<span class="flag">⚑${i.n_flags}</span>` : ''}${i.picked ? '★' : ''}<div>${esc(i.title)}</div>
        <span class="muted small">${i.assignee ? '👤 ' + esc(personName(i.assignee)) : esc(i.updated_by)}</span></a>`).join('')}
      ${col.length > per ? `<a class="muted small" href="#/?status=${s}${kind ? '&kind=' + kind : ''}">+ ${col.length - per} more…</a>` : ''}</div>`; }).join('')}</div>`;
  const go = () => (location.hash = `#/board?kind=${$('#bkind').value}${$('#bmine').checked ? '&mine=1' : ''}`);
  $('#bkind').onchange = go; $('#bmine').onchange = go;
  $$('.bcard').forEach(c => (c.ondragstart = e => e.dataTransfer.setData('text/plain', c.dataset.id)));
  $$('.col').forEach(col => {
    col.ondragover = e => { e.preventDefault(); col.classList.add('over'); };
    col.ondragleave = () => col.classList.remove('over');
    col.ondrop = async e => {
      e.preventDefault(); col.classList.remove('over');
      try { await api('PUT', '/api/items/' + e.dataTransfer.getData('text/plain'), { status: col.dataset.s }); } catch (err) { toast(err.message, true); }
      viewBoard(q);
    };
  });
  const quick = $('[data-quick]');
  if (quick) quick.onsubmit = async e => {
    e.preventDefault(); const t = $('input', quick).value.trim(); if (!t) return;
    await api('POST', '/api/items', { kind: kind || 'note', title: t, status: 'idea' }); viewBoard(q);
  };
}

// ---------------------------------------------------------------- activity
async function viewActivity() {
  const rows = await api('GET', '/api/activity?limit=300');
  app.innerHTML = `<section class="card list"><div class="listhead"><b>Activity</b></div>${rows.map(a => `<div class="row">
    <span class="muted small">${when(a.at)}</span><b>${esc(personName(a.user))}</b> ${esc(a.action)}
    ${a.item_id ? `<a href="#/item/${a.item_id}">${badge(a.kind)} ${esc(a.title)}</a>` : ''}<span class="muted">${esc(a.detail)}</span></div>`).join('')}</section>`;
}

// ---------------------------------------------------------------- export
async function viewExport() {
  app.innerHTML = `<section class="card"><h2>Export for Claude</h2>
    <p class="muted">One Markdown file with each item's content, number checks, SQL, warnings, changes and discussion. Claude turns it into Datus files;
      after that, move the items to <b>Published</b>.</p>
    <div class="toolbar"><label><input type="checkbox" id="xa" checked> Approved</label>
      <label><input type="checkbox" id="xp" checked> Picked (★)</label>
      <label><input type="checkbox" id="xf"> Open flags</label>
      <label>Changed since <input type="date" id="xs"></label>
      <button class="btn primary" id="xgo">Preview</button><button class="btn" id="xdl">Download .md</button><button class="btn" id="xcp">Copy</button></div>
    <pre id="xout" class="export">Choose a scope and press Preview.</pre></section>`;
  const get = () => api('GET', `/api/export?approved=${+$('#xa').checked}&picked=${+$('#xp').checked}&flagged=${+$('#xf').checked}&since=${$('#xs').value}`);
  $('#xgo').onclick = async () => ($('#xout').textContent = await get());
  $('#xcp').onclick = async () => { await navigator.clipboard.writeText(await get()); toast('Copied'); };
  $('#xdl').onclick = async () => {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([await get()], { type: 'text/markdown' }));
    a.download = `semantic-studio-export-${new Date().toISOString().slice(0, 10)}.md`; a.click();
  };
}

// ---------------------------------------------------------------- users (lead)
async function viewUsers() {
  const us = await api('GET', '/api/users');
  const roleSel = (name, cur) => `<select name="${name}">${META.roles.map(r => `<option value="${r}" ${r === cur ? 'selected' : ''}>${ROLE_LABEL[r]}</option>`).join('')}</select>`;
  app.innerHTML = `<section class="card"><h2>People</h2>
    <table class="utable"><tr><th>Username</th><th>Name</th><th>Role</th><th>Email</th><th>Emails</th><th>Reset password</th><th></th></tr>
    ${us.map(u => `<tr data-uid="${u.id}"><td><b>${esc(u.username)}</b></td><td><input name="name" value="${esc(u.name)}"></td>
      <td>${roleSel('role', u.role)}</td><td><input name="email" value="${esc(u.email || '')}"></td><td class="muted small">${esc(u.notify)}</td>
      <td><input name="password" placeholder="new password" type="password"></td><td><button class="btn small" data-save>Save</button></td></tr>`).join('')}</table>
    <form id="uf" class="newform"><h3>Add a person</h3><label>Username<input name="username" required></label><label>Full name<input name="name"></label>
      <label>Role${roleSel('role', 'contributor')}</label><label>Email<input name="email" type="email"></label>
      <label>Temporary password (8+)<input name="password" required minlength="8"></label>
      <button class="btn primary">Add</button></form></section>`;
  $$('[data-save]').forEach(b => (b.onclick = async () => {
    const tr = b.closest('tr'), body = {};
    $$('input, select', tr).forEach(i => { if (i.value !== '' || i.name !== 'password') body[i.name] = i.value; });
    try { await api('PUT', '/api/users/' + tr.dataset.uid, body); PEOPLE = await api('GET', '/api/people'); toast('Saved'); } catch (err) { toast(err.message, true); }
  }));
  $('#uf').onsubmit = async e => {
    e.preventDefault(); const f = Object.fromEntries(new FormData(e.target));
    try { await api('POST', '/api/users', f); PEOPLE = await api('GET', '/api/people'); toast('Added ' + f.username); viewUsers(); } catch (err) { toast(err.message, true); }
  };
}

start().catch(() => showLogin());
