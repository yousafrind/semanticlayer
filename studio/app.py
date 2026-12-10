"""Semantic Studio: a shared workspace for building the Gourmet semantic layer.

Anyone signed in can add, edit, delete, flag, comment on and brainstorm items
(tables, joins, rules, reports, metrics, notes). Every save is a revision.
The admin picks items and exports them as one Markdown bundle that is turned
into Datus knowledge-base files.
"""
import difflib
import hashlib
import hmac
import json
import os
import secrets
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from fastapi import Body, Depends, FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles

DB_PATH = os.environ.get('STUDIO_DB', str(Path(__file__).parent / 'studio.db'))
STATIC = Path(__file__).parent / 'static'

KINDS = {
    'table': ['source', 'primary_key', 'business_scope', 'reports', 'columns'],
    'join': ['from_table', 'from_column', 'to_table', 'to_column', 'reports'],
    'rule': ['source_file'],
    'report': ['procedure', 'area', 'parameters', 'main_tables', 'notes'],
    'metric': ['expression', 'time_column', 'unit', 'source_report', 'test_month', 'expected_value'],
    'template': ['file', 'source_report', 'parameters'],
    'note': [],
}
STATUSES = ['idea', 'discuss', 'draft', 'agreed', 'built', 'rejected']
VERDICTS = ['correct', 'needs-fix', 'delete', 'question']

SCHEMA = """
create table if not exists users(id integer primary key, username text unique not null, name text,
  pw_hash text not null, is_admin integer default 0, created_at text);
create table if not exists sessions(token text primary key, user_id integer not null, created_at text);
create table if not exists items(id integer primary key, kind text not null, title text not null,
  body text default '', fields text default '{}', status text default 'draft', picked integer default 0,
  deleted integer default 0, created_by text, created_at text, updated_by text, updated_at text);
create index if not exists items_kind on items(kind, deleted);
create table if not exists revisions(id integer primary key, item_id integer not null, at text, user text,
  snapshot text not null);
create table if not exists comments(id integer primary key, item_id integer not null, at text, user text,
  kind text default 'comment', verdict text, text text default '', resolved integer default 0);
create table if not exists activity(id integer primary key, at text, user text, action text,
  item_id integer, detail text);
"""


def now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S.%f')


def connect(path=None):
    c = sqlite3.connect(path or DB_PATH, check_same_thread=False)
    c.row_factory = sqlite3.Row
    c.executescript(SCHEMA)
    c.execute('pragma journal_mode=wal')
    return c


def hash_pw(pw, salt=None):
    salt = salt or secrets.token_hex(16)
    return salt + '$' + hashlib.scrypt(pw.encode(), salt=salt.encode(), n=2 ** 14, r=8, p=1).hex()


def check_pw(pw, stored):
    salt = stored.split('$', 1)[0]
    return hmac.compare_digest(hash_pw(pw, salt), stored)


def add_user(c, username, password, name=None, is_admin=False):
    c.execute('insert into users(username,name,pw_hash,is_admin,created_at) values(?,?,?,?,?)',
              (username, name or username, hash_pw(password), int(is_admin), now()))
    c.commit()


def snapshot(row):
    return json.dumps({k: row[k] for k in ('title', 'body', 'fields', 'status', 'deleted')})


def log(c, user, action, item_id=None, detail=''):
    c.execute('insert into activity(at,user,action,item_id,detail) values(?,?,?,?,?)', (now(), user, action, item_id, detail))


def create_item(c, kind, title, body='', fields=None, status='draft', user='system'):
    if kind not in KINDS:
        raise HTTPException(400, f'unknown kind {kind}')
    t = now()
    cur = c.execute('insert into items(kind,title,body,fields,status,created_by,created_at,updated_by,updated_at) '
                    'values(?,?,?,?,?,?,?,?,?)', (kind, title.strip(), body, json.dumps(fields or {}), status, user, t, user, t))
    row = c.execute('select * from items where id=?', (cur.lastrowid,)).fetchone()
    c.execute('insert into revisions(item_id,at,user,snapshot) values(?,?,?,?)', (row['id'], t, user, snapshot(row)))
    log(c, user, 'created', row['id'], f'{kind}: {title}')
    return row['id']


def item_dict(r, full=False):
    d = {k: r[k] for k in r.keys() if full or k != 'body'}
    d['fields'] = json.loads(r['fields'])
    return d


# ---------------------------------------------------------------- app
app = FastAPI(title='Semantic Studio')
DB = None


def db():
    global DB
    if DB is None:
        DB = connect()
    return DB


def user(request: Request, c=Depends(db)):
    tok = request.cookies.get('sid')
    row = tok and c.execute('select u.* from sessions s join users u on u.id=s.user_id where s.token=?', (tok,)).fetchone()
    if not row:
        raise HTTPException(401, 'sign in')
    return row


def admin(u=Depends(user)):
    if not u['is_admin']:
        raise HTTPException(403, 'admin only')
    return u


@app.post('/api/login')
def login(response: Response, p: dict = Body(...), c=Depends(db)):
    u = c.execute('select * from users where username=?', (p.get('username', ''),)).fetchone()
    if not u or not check_pw(p.get('password', ''), u['pw_hash']):
        raise HTTPException(401, 'wrong username or password')
    tok = secrets.token_urlsafe(32)
    c.execute('insert into sessions values(?,?,?)', (tok, u['id'], now()))
    c.commit()
    response.set_cookie('sid', tok, httponly=True, samesite='lax', max_age=60 * 60 * 24 * 30)
    return {'username': u['username'], 'name': u['name'], 'is_admin': bool(u['is_admin'])}


@app.post('/api/logout')
def logout(request: Request, response: Response, c=Depends(db)):
    c.execute('delete from sessions where token=?', (request.cookies.get('sid'),))
    c.commit()
    response.delete_cookie('sid')
    return {'ok': True}


@app.get('/api/me')
def me(u=Depends(user)):
    return {'username': u['username'], 'name': u['name'], 'is_admin': bool(u['is_admin'])}


@app.get('/api/users')
def users(u=Depends(admin), c=Depends(db)):
    return [dict(id=r['id'], username=r['username'], name=r['name'], is_admin=bool(r['is_admin']))
            for r in c.execute('select * from users order by username')]


@app.post('/api/users')
def new_user(p: dict = Body(...), u=Depends(admin), c=Depends(db)):
    if len(p.get('password', '')) < 8:
        raise HTTPException(400, 'password must be at least 8 characters')
    try:
        add_user(c, p['username'].strip(), p['password'], p.get('name'), p.get('is_admin', False))
    except sqlite3.IntegrityError:
        raise HTTPException(409, 'username taken')
    return {'ok': True}


@app.get('/api/meta')
def meta(u=Depends(user)):
    return {'kinds': KINDS, 'statuses': STATUSES, 'verdicts': VERDICTS}


@app.get('/api/items')
def list_items(kind: str = '', status: str = '', q: str = '', picked: int = 0, deleted: int = 0, flagged: int = 0,
               u=Depends(user), c=Depends(db)):
    sql = ("select i.*, (select count(*) from comments where item_id=i.id) n_comments, "
           "(select count(*) from comments where item_id=i.id and resolved=0 and (kind='flag' or verdict in ('needs-fix','delete','question'))) n_flags "
           "from items i where deleted=?")
    args = [deleted]
    if kind:
        sql += ' and kind=?'; args.append(kind)
    if status:
        sql += ' and status=?'; args.append(status)
    if picked:
        sql += ' and picked=1'
    if q:
        sql += ' and (title like ? or body like ? or fields like ?)'; args += [f'%{q}%'] * 3
    sql += ' order by updated_at desc, id desc'
    rows = [dict(item_dict(r), n_comments=r['n_comments'], n_flags=r['n_flags']) for r in c.execute(sql, args)]
    return [r for r in rows if r['n_flags']] if flagged else rows


@app.get('/api/items/{iid}')
def get_item(iid: int, u=Depends(user), c=Depends(db)):
    r = c.execute('select * from items where id=?', (iid,)).fetchone()
    if not r:
        raise HTTPException(404, 'not found')
    d = item_dict(r, full=True)
    d['comments'] = [dict(x) for x in c.execute('select * from comments where item_id=? order by id', (iid,))]
    d['backlinks'] = [dict(id=x['id'], title=x['title'], kind=x['kind']) for x in c.execute(
        "select id,title,kind from items where deleted=0 and id<>? and (body like ? or fields like ?)",
        (iid, f'%[[{r["title"]}]]%', f'%"{r["title"]}"%'))]
    return d


@app.get('/api/resolve')
def resolve(title: str, u=Depends(user), c=Depends(db)):
    r = c.execute("select id from items where deleted=0 and lower(title)=lower(?) order by kind='table' desc limit 1", (title,)).fetchone()
    if not r:
        raise HTTPException(404, 'no page with that title')
    return {'id': r['id']}


@app.post('/api/items')
def new_item(p: dict = Body(...), u=Depends(user), c=Depends(db)):
    if not p.get('title', '').strip():
        raise HTTPException(400, 'title required')
    iid = create_item(c, p.get('kind', 'note'), p['title'], p.get('body', ''), p.get('fields'),
                      p.get('status', 'idea' if p.get('kind', 'note') == 'note' else 'draft'), u['username'])
    c.commit()
    return {'id': iid}


@app.put('/api/items/{iid}')
def update_item(iid: int, p: dict = Body(...), u=Depends(user), c=Depends(db)):
    r = c.execute('select * from items where id=?', (iid,)).fetchone()
    if not r:
        raise HTTPException(404, 'not found')
    if p.get('base_updated_at') and p['base_updated_at'] != r['updated_at']:
        raise HTTPException(409, f"{r['updated_by']} changed this at {r['updated_at']}; reload before saving")
    if 'status' in p and p['status'] not in STATUSES:
        raise HTTPException(400, 'unknown status')
    new = {'title': p.get('title', r['title']), 'body': p.get('body', r['body']),
           'fields': json.dumps(p['fields']) if 'fields' in p else r['fields'],
           'status': p.get('status', r['status']), 'picked': int(p.get('picked', r['picked']))}
    content_changed = any(new[k] != r[k] for k in ('title', 'body', 'fields', 'status'))
    t = now()
    c.execute('update items set title=?,body=?,fields=?,status=?,picked=?,updated_by=?,updated_at=? where id=?',
              (new['title'], new['body'], new['fields'], new['status'], new['picked'], u['username'], t, iid))
    row = c.execute('select * from items where id=?', (iid,)).fetchone()
    if content_changed:
        c.execute('insert into revisions(item_id,at,user,snapshot) values(?,?,?,?)', (iid, t, u['username'], snapshot(row)))
        what = [k for k in ('title', 'body', 'fields', 'status') if new[k] != r[k]]
        log(c, u['username'], 'edited', iid, ', '.join(what) + (f" -> {new['status']}" if 'status' in what else ''))
    elif new['picked'] != r['picked']:
        log(c, u['username'], 'picked' if new['picked'] else 'unpicked', iid)
    c.commit()
    return item_dict(row, full=True)


@app.delete('/api/items/{iid}')
def delete_item(iid: int, u=Depends(user), c=Depends(db)):
    c.execute('update items set deleted=1,updated_by=?,updated_at=? where id=?', (u['username'], now(), iid))
    log(c, u['username'], 'deleted', iid)
    c.commit()
    return {'ok': True}


@app.post('/api/items/{iid}/restore')
def restore_item(iid: int, u=Depends(user), c=Depends(db)):
    c.execute('update items set deleted=0,updated_by=?,updated_at=? where id=?', (u['username'], now(), iid))
    log(c, u['username'], 'restored', iid)
    c.commit()
    return {'ok': True}


@app.get('/api/items/{iid}/revisions')
def revisions(iid: int, u=Depends(user), c=Depends(db)):
    revs = [dict(r) for r in c.execute('select * from revisions where item_id=? order by id desc', (iid,))]
    for i, r in enumerate(revs):
        prev = json.loads(revs[i + 1]['snapshot']) if i + 1 < len(revs) else {'title': '', 'body': '', 'fields': '{}', 'status': ''}
        cur = json.loads(r['snapshot'])
        r['diff'] = ''.join(difflib.unified_diff(as_text(prev).splitlines(True), as_text(cur).splitlines(True), 'before', 'after', n=1))
    return revs


def as_text(s):
    f = json.loads(s['fields']) if isinstance(s['fields'], str) else s['fields']
    return f"# {s['title']}\nstatus: {s['status']}\n" + ''.join(f'{k}: {v}\n' for k, v in f.items()) + '\n' + s['body'] + '\n'


@app.post('/api/items/{iid}/revisions/{rid}/restore')
def restore_revision(iid: int, rid: int, u=Depends(user), c=Depends(db)):
    r = c.execute('select snapshot from revisions where id=? and item_id=?', (rid, iid)).fetchone()
    if not r:
        raise HTTPException(404, 'revision not found')
    s = json.loads(r['snapshot'])
    return update_item(iid, {'title': s['title'], 'body': s['body'], 'fields': json.loads(s['fields']), 'status': s['status']}, u, c)


@app.post('/api/items/{iid}/comments')
def add_comment(iid: int, p: dict = Body(...), u=Depends(user), c=Depends(db)):
    kind = p.get('kind', 'comment')
    verdict = p.get('verdict') or None
    if kind not in ('comment', 'flag', 'verdict') or (verdict and verdict not in VERDICTS):
        raise HTTPException(400, 'bad comment')
    if not (p.get('text', '').strip() or verdict):
        raise HTTPException(400, 'empty comment')
    c.execute('insert into comments(item_id,at,user,kind,verdict,text) values(?,?,?,?,?,?)',
              (iid, now(), u['username'], kind, verdict, p.get('text', '')))
    log(c, u['username'], {'flag': 'flagged', 'verdict': 'verdict'}.get(kind, 'commented'), iid, verdict or p.get('text', '')[:80])
    c.commit()
    return {'ok': True}


@app.put('/api/comments/{cid}')
def resolve_comment(cid: int, p: dict = Body(...), u=Depends(user), c=Depends(db)):
    c.execute('update comments set resolved=? where id=?', (int(p.get('resolved', 1)), cid))
    row = c.execute('select item_id from comments where id=?', (cid,)).fetchone()
    log(c, u['username'], 'resolved' if p.get('resolved', 1) else 'reopened', row and row['item_id'])
    c.commit()
    return {'ok': True}


@app.get('/api/graph')
def graph(u=Depends(user), c=Depends(db)):
    tables = {r['title']: r for r in c.execute("select * from items where kind='table' and deleted=0")}
    nodes = [dict(id=r['id'], title=t, status=r['status'], reports=json.loads(r['fields']).get('reports', 0)) for t, r in tables.items()]
    edges = []
    for r in c.execute("select * from items where kind='join' and deleted=0"):
        f = json.loads(r['fields'])
        a, b = tables.get(f.get('from_table')), tables.get(f.get('to_table'))
        if a and b:
            edges.append(dict(id=r['id'], source=a['id'], target=b['id'], status=r['status'],
                              label=f"{f.get('from_column')} = {f.get('to_column')}", reports=f.get('reports', 0)))
    return {'nodes': nodes, 'edges': edges}


@app.get('/api/activity')
def activity(limit: int = 100, u=Depends(user), c=Depends(db)):
    return [dict(r) for r in c.execute('select a.*, i.title, i.kind from activity a left join items i on i.id=a.item_id '
                                      'order by a.id desc limit ?', (min(limit, 500),))]


@app.get('/api/export', response_class=PlainTextResponse)
def export(picked: int = 1, flagged: int = 0, since: str = '', u=Depends(user), c=Depends(db)):
    ids = set()
    if picked:
        ids |= {r['id'] for r in c.execute('select id from items where picked=1')}
    if flagged:
        ids |= {r['item_id'] for r in c.execute("select item_id from comments where resolved=0 and (kind='flag' or verdict in ('needs-fix','delete','question'))")}
    if since:
        ids |= {r['item_id'] for r in c.execute('select item_id from activity where at>=? and item_id is not null', (since,))}
    out = [f'# Semantic Studio export', '', f'Exported {now()} UTC by {u["username"]}. '
           f'Scope: {"picked " if picked else ""}{"flagged " if flagged else ""}{"changed since " + since if since else ""}. {len(ids)} items.', '']
    for r in c.execute(f'select * from items where id in ({",".join("?" * len(ids))}) order by kind, title', list(ids)) if ids else []:
        f = json.loads(r['fields'])
        out += [f"## [{r['kind']}] {r['title']}", '',
                f"id {r['id']} · status **{r['status']}**{' · DELETED' if r['deleted'] else ''}{' · picked' if r['picked'] else ''} · "
                f"last edit {r['updated_by']} {r['updated_at']}", '']
        out += [f'- **{k}**: {v}' for k, v in f.items() if k != 'columns' and v not in ('', None)] + ['']
        if r['body'].strip():
            out += ['### Content', '', r['body'].strip(), '']
        first = c.execute('select snapshot from revisions where item_id=? order by id limit 1', (r['id'],)).fetchone()
        if first:
            diff = ''.join(difflib.unified_diff(as_text(json.loads(first['snapshot'])).splitlines(True),
                                                as_text(dict(r)).splitlines(True), 'original', 'now', n=1))
            if diff:
                out += ['### Changes since it was created', '', '```diff', diff.rstrip(), '```', '']
        cs = list(c.execute('select * from comments where item_id=? order by id', (r['id'],)))
        if cs:
            out += ['### Comments and flags', '']
            out += [f"- {x['at']} **{x['user']}** {x['kind']}{' [' + x['verdict'] + ']' if x['verdict'] else ''}"
                    f"{' (resolved)' if x['resolved'] else ''}: {x['text']}" for x in cs] + ['']
    return '\n'.join(out)


@app.get('/')
def index():
    return FileResponse(STATIC / 'index.html')


app.mount('/static', StaticFiles(directory=STATIC), name='static')
