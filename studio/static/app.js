// Semantic Studio front end: plain JS, hash routes, no build step.
'use strict';

const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const app = $('#app');
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const KIND_LABEL = { table: 'Table', join: 'Join', rule: 'Rule', report: 'Report', metric: 'Metric', template: 'SQL template', note: 'Note' };
// starter diagrams for people who do not know Mermaid: pick one, then edit the words
const DIAGRAMS = {
  'Process flow': 'flowchart LR\n  A[Order booked] --> B{Stock available?}\n  B -- Yes --> C[Loaded on van]\n  B -- No --> D[Order pending]\n  C --> E[Delivered to outlet]',
  'Who does what (sequence)': 'sequenceDiagram\n  participant PreSeller\n  participant Distribution\n  participant Outlet\n  PreSeller->>Outlet: Books order\n  PreSeller->>Distribution: Sends order\n  Distribution->>Outlet: Delivers and invoices',
  'Tables and links (ER)': 'erDiagram\n  OutletSale ||--o{ OutletSaleDetail : "OutletSaleId"\n  RouteMaster ||--o{ OutletSale : "RouteId"',
  'Brainstorm (mind map)': 'mindmap\n  root((Net sales))\n    Gross sale\n    Trade discount\n    Returns\n    Free scheme units',
  'Timeline': 'timeline\n  title Month close\n  Day 1 : Targets loaded\n  Day 2-30 : Daily sales\n  Day 31 : Achievement review',
};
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
const VERDICT_LABEL = { correct: 'Correct', 'needs-fix': 'Needs fix', delete: 'Delete it', question: 'Question' };
let ME = null, META = null, cy = null;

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
  clearTimeout(toast.h); toast.h = setTimeout(() => (t.hidden = true), 3500);
}

const badge = k => `<span class="kind k-${esc(k)}">${esc(KIND_LABEL[k] || k)}</span>`;
const pill = s => `<span class="status s-${esc(s)}">${esc(s)}</span>`;
const when = t => esc((t || '').slice(0, 16));

// ---------------------------------------------------------------- markdown
let mid = 0;
async function renderMd(el, md) {
  const linked = (md || '').replace(/\[\[([^\]]+)\]\]/g, (_, t) => `[${t}](#/find/${encodeURIComponent(t)})`);
  el.innerHTML = DOMPurify.sanitize(marked.parse(linked));
  for (const code of $$('code.language-mermaid', el)) {
    const box = document.createElement('div');
    box.className = 'mermaid-box';
    code.parentElement.replaceWith(box);
    try { box.innerHTML = (await mermaid.render('m' + (++mid), code.textContent)).svg; }
    catch (e) { box.innerHTML = `<div class="err">Diagram error: ${esc(e.message || e)}</div><pre>${esc(code.textContent)}</pre>`; }
  }
}

// ---------------------------------------------------------------- auth
function showLogin() {
  $('#top').hidden = true;
  app.innerHTML = `<form class="login card" id="lf"><h1>Semantic Studio</h1>
    <p class="muted">Gourmet semantic layer workspace</p>
    <label>Username<input name="username" autofocus required></label>
    <label>Password<input name="password" type="password" required></label>
    <button class="btn primary">Sign in</button><p class="err" id="lerr"></p></form>`;
  $('#lf').onsubmit = async e => {
    e.preventDefault();
    const f = new FormData(e.target);
    try { await api('POST', '/api/login', Object.fromEntries(f)); start(); }
    catch (err) { $('#lerr').textContent = err.message; }
  };
}

async function start() {
  try { ME = await api('GET', '/api/me'); META = await api('GET', '/api/meta'); } catch { return; }
  $('#top').hidden = false;
  $('#who').textContent = ME.name;
  $('#nav-users').hidden = !ME.is_admin;
  route();
}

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
    activity: viewActivity, export: viewExport, users: viewUsers, find: () => find(decodeURIComponent(parts[1])) };
  (views[parts[0]] || (() => viewExplore(q)))().catch(e => toast(e.message, true));
}

async function find(title) {
  try { const r = await api('GET', '/api/resolve?title=' + encodeURIComponent(title)); location.replace('#/item/' + r.id); }
  catch { if (confirm(`No page called "${title}". Create it as a note?`)) location.hash = '#/new?kind=note&title=' + encodeURIComponent(title); else history.back(); }
}

// ---------------------------------------------------------------- explore
async function viewExplore(q) {
  const f = { kind: q.get('kind') || '', status: q.get('status') || '', q: q.get('q') || '', picked: q.get('picked') || '',
    flagged: q.get('flagged') || '', deleted: q.get('deleted') || '' };
  $('#search').value = f.q;
  const qs = new URLSearchParams(Object.entries(f).filter(([, v]) => v)).toString();
  const items = await api('GET', '/api/items?' + qs);
  const link = (k, v) => { const n = new URLSearchParams(qs); v ? n.set(k, v) : n.delete(k); return '#/?' + n; };
  const chips = (k, vals, labels = {}) => [['', 'All'], ...vals.map(v => [v, labels[v] || v])]
    .map(([v, l]) => `<a class="chip ${f[k] === v ? 'on' : ''}" href="${link(k, v)}">${esc(l)}</a>`).join('');
  app.innerHTML = `<div class="explore">
    <aside class="card filters">
      <h3>Type</h3>${chips('kind', Object.keys(META.kinds), KIND_LABEL)}
      <h3>Status</h3>${chips('status', META.statuses)}
      <h3>Show</h3>
      <a class="chip ${f.flagged ? 'on' : ''}" href="${link('flagged', f.flagged ? '' : '1')}">⚑ Open flags</a>
      <a class="chip ${f.picked ? 'on' : ''}" href="${link('picked', f.picked ? '' : '1')}">★ Picked for Claude</a>
      <a class="chip ${f.deleted ? 'on' : ''}" href="${link('deleted', f.deleted ? '' : '1')}">🗑 Deleted</a>
    </aside>
    <section class="card list">
      <div class="listhead"><b>${items.length}</b> items${f.q ? ` matching “${esc(f.q)}”` : ''}</div>
      ${items.map(i => `<a class="row" href="#/item/${i.id}">
        ${badge(i.kind)}<span class="title">${i.picked ? '★ ' : ''}${esc(i.title)}</span>
        ${i.n_flags ? `<span class="flag">⚑ ${i.n_flags}</span>` : ''}${i.n_comments ? `<span class="muted">💬 ${i.n_comments}</span>` : ''}
        ${pill(i.status)}<span class="muted small">${esc(i.updated_by)} · ${when(i.updated_at)}</span></a>`).join('')
      || '<p class="muted pad">Nothing here yet.</p>'}
    </section></div>`;
}

// ---------------------------------------------------------------- item
async function viewItem(id, editing = false) {
  const it = await api('GET', '/api/items/' + id);
  const keys = [...new Set([...(META.kinds[it.kind] || []), ...Object.keys(it.fields)])];
  const openFlags = it.comments.filter(c => !c.resolved && (c.kind === 'flag' || ['needs-fix', 'delete', 'question'].includes(c.verdict))).length;
  app.innerHTML = `<div class="item">
    <section class="card main">
      <div class="itemhead">${badge(it.kind)}
        ${editing ? `<input id="e-title" class="title-in" value="${esc(it.title)}">` : `<h1>${esc(it.title)}</h1>`}
      </div>
      <div class="toolbar">
        <select id="status">${META.statuses.map(s => `<option ${s === it.status ? 'selected' : ''}>${s}</option>`).join('')}</select>
        <button class="btn ${it.picked ? 'on' : ''}" id="pick">${it.picked ? '★ Picked for Claude' : '☆ Pick for Claude'}</button>
        ${editing ? `<button class="btn primary" id="save">Save</button><button class="btn" id="cancel">Cancel</button>`
                  : `<button class="btn primary" id="edit">Edit</button>`}
        <button class="btn" id="hist">History</button>
        ${it.deleted ? `<button class="btn" id="undel">Restore</button><span class="flag">Deleted</span>` : `<button class="btn danger" id="del">Delete</button>`}
        <span class="muted small">edited by ${esc(it.updated_by)} · ${when(it.updated_at)}</span>
      </div>
      <div class="fields" id="fields">${keys.map(k => editing
        ? `<label>${esc(k)}<input data-k="${esc(k)}" value="${esc(it.fields[k] ?? '')}"></label>`
        : (it.fields[k] !== undefined && it.fields[k] !== '' ? `<div><span class="muted">${esc(k)}</span><b>${esc(it.fields[k])}</b></div>` : '')).join('')}
        ${editing ? `<button class="btn link" id="addf">+ field</button>` : ''}</div>
      ${editing ? `<div class="editor"><textarea id="e-body" spellcheck="true">${esc(it.body)}</textarea><div class="md preview" id="pv"></div></div>
        <p class="muted small">${diagramPicker()} Markdown. <code>[[Page title]]</code> links pages; a <code>\`\`\`mermaid</code> block draws a diagram.</p>`
        : `<div class="md" id="body"></div>`}
      <div id="history"></div>
    </section>
    <aside class="side">
      <section class="card"><h3>Review ${openFlags ? `<span class="flag">⚑ ${openFlags} open</span>` : ''}</h3>
        <div class="verdicts">${META.verdicts.map(v => `<button class="btn v-${v}" data-v="${v}">${VERDICT_LABEL[v]}</button>`).join('')}</div>
        <textarea id="ctext" placeholder="Comment, or what is correct and where it comes from (report, Excel, month)…"></textarea>
        <div class="row-btns"><button class="btn" id="comment">Comment</button><button class="btn danger" id="flag">⚑ Flag</button></div>
        <div class="comments">${it.comments.slice().reverse().map(c => `<div class="comment ${c.resolved ? 'resolved' : ''}">
          <div><b>${esc(c.user)}</b> ${c.kind === 'flag' ? '<span class="flag">⚑ flag</span>' : ''}${c.verdict ? `<span class="verdict v-${esc(c.verdict)}">${esc(VERDICT_LABEL[c.verdict])}</span>` : ''}
          <span class="muted small">${when(c.at)}</span>
          <button class="btn link small" data-res="${c.id}" data-to="${c.resolved ? 0 : 1}">${c.resolved ? 'reopen' : 'resolve'}</button></div>
          <div>${esc(c.text)}</div></div>`).join('') || '<p class="muted">No comments yet.</p>'}</div>
      </section>
      <section class="card"><h3>Linked from</h3>${it.backlinks.map(b => `<a class="row" href="#/item/${b.id}">${badge(b.kind)}<span class="title">${esc(b.title)}</span></a>`).join('') || '<p class="muted">Nothing links here.</p>'}</section>
    </aside></div>`;

  const put = async body => { const r = await api('PUT', '/api/items/' + id, { base_updated_at: it.updated_at, ...body }); return r; };
  $('#status').onchange = async e => { await put({ status: e.target.value }); toast('Status: ' + e.target.value); viewItem(id, editing); };
  $('#pick').onclick = async () => { await put({ picked: it.picked ? 0 : 1 }); viewItem(id, editing); };
  $('#hist').onclick = () => showHistory(id);
  if (it.deleted) $('#undel').onclick = async () => { await api('POST', `/api/items/${id}/restore`); viewItem(id); };
  else $('#del').onclick = async () => { if (confirm('Delete this item? It can be restored from Deleted.')) { await api('DELETE', '/api/items/' + id); toast('Deleted'); viewItem(id); } };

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
  $('#history').innerHTML = `<h3>History</h3>` + revs.map((r, i) => `<details class="rev"><summary>${when(r.at)} · <b>${esc(r.user)}</b>
    ${i === 0 ? '<span class="muted">(current)</span>' : `<button class="btn small" data-rev="${r.id}">Restore this version</button>`}</summary>
    <pre class="diff">${esc(r.diff).replace(/^(\+.*)$/gm, '<ins>$1</ins>').replace(/^(-.*)$/gm, '<del>$1</del>')}</pre></details>`).join('');
  $$('[data-rev]').forEach(b => (b.onclick = async e => { e.preventDefault(); await api('POST', `/api/items/${id}/revisions/${b.dataset.rev}/restore`); toast('Restored'); viewItem(id); }));
  $('#history').scrollIntoView({ behavior: 'smooth' });
}

// ---------------------------------------------------------------- new
async function viewNew(q) {
  const kind = q.get('kind') || 'note';
  app.innerHTML = `<form class="card newform" id="nf"><h2>New item</h2>
    <label>Type<select name="kind">${Object.keys(META.kinds).map(k => `<option value="${k}" ${k === kind ? 'selected' : ''}>${KIND_LABEL[k]}</option>`).join('')}</select></label>
    <label>Title<input name="title" required value="${esc(q.get('title') || '')}" autofocus></label>
    <label>Content (Markdown, optional)<textarea name="body" rows="8" placeholder="Idea, rule, question, diagram…"></textarea></label>
    <p>${diagramPicker()}</p>
    <button class="btn primary">Create</button></form>`;
  wireDiagramPicker($('.dpick'), $('#nf textarea'));
  $('#nf').onsubmit = async e => {
    e.preventDefault();
    const r = await api('POST', '/api/items', Object.fromEntries(new FormData(e.target)));
    location.hash = '#/item/' + r.id;
  };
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
      <span class="muted small">${g.nodes.length} tables · ${g.edges.length} joins. Click a table to focus on its neighbours; double-click to open.</span>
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
      { selector: 'node[status = "agreed"], node[status = "built"]', style: { 'background-color': '#1a9e5c' } },
      { selector: 'node[status = "rejected"]', style: { 'background-color': '#c23b3b' } },
      { selector: 'edge', style: { width: e => 1 + Math.min(e.data('reports'), 60) / 12, 'line-color': '#b9c2d6', 'curve-style': 'bezier',
        'target-arrow-shape': 'triangle', 'target-arrow-color': '#b9c2d6', 'arrow-scale': 0.7 } },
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
      n.connectedEdges().map(e => `<a class="row" href="#/item/${e.data('iid')}"><span class="title small">${esc(cy.$id(e.data('source')).data('label'))} → ${esc(cy.$id(e.data('target')).data('label'))}<br><span class="muted">${esc(e.data('label'))} · ${e.data('reports')} reports</span></span></a>`).join('');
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
  const kind = q.get('kind') ?? 'note';
  const items = await api('GET', '/api/items?' + (kind ? 'kind=' + kind : ''));
  app.innerHTML = `<div class="boardhead card"><b>Board</b>
    <select id="bkind"><option value="">All types</option>${Object.keys(META.kinds).map(k => `<option value="${k}" ${k === kind ? 'selected' : ''}>${KIND_LABEL[k]}s</option>`).join('')}</select>
    <span class="muted small">Drag cards between columns to change status.</span></div>
    <div class="board">${META.statuses.map(s => `<div class="col" data-s="${s}"><h3>${pill(s)} <span class="muted">${items.filter(i => i.status === s).length}</span></h3>
      ${s === 'idea' ? `<form class="quick" data-quick><input placeholder="+ New idea… (Enter)"></form>` : ''}
      ${items.filter(i => i.status === s).slice(0, 200).map(i => `<a class="bcard" draggable="true" data-id="${i.id}" href="#/item/${i.id}">
        ${badge(i.kind)} ${i.n_flags ? `<span class="flag">⚑${i.n_flags}</span>` : ''}${i.picked ? '★' : ''}<div>${esc(i.title)}</div>
        <span class="muted small">${esc(i.updated_by)}</span></a>`).join('')}</div>`).join('')}</div>`;
  $('#bkind').onchange = e => (location.hash = '#/board?kind=' + e.target.value);
  $$('.bcard').forEach(c => (c.ondragstart = e => e.dataTransfer.setData('text/plain', c.dataset.id)));
  $$('.col').forEach(col => {
    col.ondragover = e => { e.preventDefault(); col.classList.add('over'); };
    col.ondragleave = () => col.classList.remove('over');
    col.ondrop = async e => {
      e.preventDefault(); col.classList.remove('over');
      await api('PUT', '/api/items/' + e.dataTransfer.getData('text/plain'), { status: col.dataset.s });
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
    <span class="muted small">${when(a.at)}</span><b>${esc(a.user)}</b> ${esc(a.action)}
    ${a.item_id ? `<a href="#/item/${a.item_id}">${badge(a.kind)} ${esc(a.title)}</a>` : ''}<span class="muted">${esc(a.detail)}</span></div>`).join('')}</section>`;
}

// ---------------------------------------------------------------- export
async function viewExport() {
  app.innerHTML = `<section class="card"><h2>Export for Claude</h2>
    <p class="muted">Bundles items with their content, changes since creation and all comments into one Markdown file.</p>
    <div class="toolbar"><label><input type="checkbox" id="xp" checked> Picked (★)</label>
      <label><input type="checkbox" id="xf"> Open flags</label>
      <label>Changed since <input type="date" id="xs"></label>
      <button class="btn primary" id="xgo">Preview</button><button class="btn" id="xdl">Download .md</button><button class="btn" id="xcp">Copy</button></div>
    <pre id="xout" class="export">Choose a scope and press Preview.</pre></section>`;
  const get = () => api('GET', `/api/export?picked=${+$('#xp').checked}&flagged=${+$('#xf').checked}&since=${$('#xs').value}`);
  $('#xgo').onclick = async () => ($('#xout').textContent = await get());
  $('#xcp').onclick = async () => { await navigator.clipboard.writeText(await get()); toast('Copied'); };
  $('#xdl').onclick = async () => {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([await get()], { type: 'text/markdown' }));
    a.download = `semantic-studio-export-${new Date().toISOString().slice(0, 10)}.md`; a.click();
  };
}

// ---------------------------------------------------------------- users
async function viewUsers() {
  const us = await api('GET', '/api/users');
  app.innerHTML = `<section class="card"><h2>People</h2>${us.map(u => `<div class="row"><b>${esc(u.username)}</b> ${esc(u.name)} ${u.is_admin ? pill('admin') : ''}</div>`).join('')}
    <form id="uf" class="newform"><h3>Add a person</h3><label>Username<input name="username" required></label><label>Full name<input name="name"></label>
    <label>Temporary password (8+)<input name="password" required minlength="8"></label><label><input type="checkbox" name="is_admin"> Admin</label>
    <button class="btn primary">Add</button></form></section>`;
  $('#uf').onsubmit = async e => {
    e.preventDefault(); const f = Object.fromEntries(new FormData(e.target)); f.is_admin = !!f.is_admin;
    try { await api('POST', '/api/users', f); toast('Added ' + f.username); viewUsers(); } catch (err) { toast(err.message, true); }
  };
}

function debounce(fn, ms) { let h; return (...a) => { clearTimeout(h); h = setTimeout(() => fn(...a), ms); }; }

start().catch(() => showLogin());
