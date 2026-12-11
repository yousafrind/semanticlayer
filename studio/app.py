"""Semantic Studio: a shared workspace for building the Gourmet semantic layer.

Every item (table, join, rule, report, metric, template, note) moves through one workflow:

  idea -> define (BA) -> map (data engineer) -> check (BA / reviewer) -> approved (lead) -> published

Each stage has an owner role; handing off notifies the next owner (in-app, and by email
instantly or in a daily digest). A check records the report number, the SQL number and
whether they agree within a tolerance. Approval is never blocked, but approvals that
skip the BA, approve one's own SQL or have no passing check are shown with warnings.
Every save is a revision. Approved items are exported as one Markdown bundle that is
turned into Datus knowledge-base files.
"""
import difflib
import hashlib
import hmac
import json
import os
import re
import secrets
import smtplib
import sqlite3
import threading
import time
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from email.message import EmailMessage
from pathlib import Path

from fastapi import Body, Depends, FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles

DB_PATH = os.environ.get('STUDIO_DB', str(Path(__file__).parent / 'studio.db'))
STATIC = Path(__file__).parent / 'static'
STUDIO_URL = os.environ.get('STUDIO_URL', 'http://localhost:8090').rstrip('/')

KINDS = {
    'table': ['source', 'primary_key', 'business_scope', 'reports', 'columns'],
    'join': ['from_table', 'from_column', 'to_table', 'to_column', 'reports'],
    'rule': ['source_file'],
    'report': ['procedure', 'area', 'parameters', 'main_tables', 'notes'],
    'metric': ['expression', 'time_column', 'unit', 'source_report', 'test_month', 'expected_value'],
    'template': ['file', 'source_report', 'parameters'],
    'query': ['template', 'parameters', 'test_month', 'compare_with', 'file'],
    'question': ['answer', 'source'],
    'note': [],
}
ROLES = ['contributor', 'ba', 'engineer', 'reviewer', 'lead']
STAGES = ['idea', 'define', 'map', 'check', 'approved', 'published', 'rejected']
STATUSES = STAGES  # the items.status column holds the stage
STAGE_OWNERS = {'idea': ('ba',), 'define': ('ba',), 'map': ('engineer',), 'check': ('ba', 'reviewer'),
                'approved': ('lead',), 'published': (), 'rejected': ()}
OLD_STATUS = {'discuss': 'define', 'draft': 'define', 'agreed': 'approved', 'built': 'published'}
VERDICTS = ['correct', 'needs-fix', 'delete', 'question']
NOTIFY = ['instant', 'digest', 'none']

SCHEMA = """
create table if not exists users(id integer primary key, username text unique not null, name text,
  pw_hash text not null, is_admin integer default 0, created_at text);
create table if not exists sessions(token text primary key, user_id integer not null, created_at text);
create table if not exists items(id integer primary key, kind text not null, title text not null,
  body text default '', fields text default '{}', status text default 'define', picked integer default 0,
  deleted integer default 0, created_by text, created_at text, updated_by text, updated_at text);
create index if not exists items_kind on items(kind, deleted);
create table if not exists revisions(id integer primary key, item_id integer not null, at text, user text,
  snapshot text not null);
create table if not exists comments(id integer primary key, item_id integer not null, at text, user text,
  kind text default 'comment', verdict text, text text default '', resolved integer default 0);
create table if not exists activity(id integer primary key, at text, user text, action text,
  item_id integer, detail text);
create table if not exists checks(id integer primary key, item_id integer not null, at text, user text,
  test_month text, report_value real, report_source text, sql_value real, sql_text text, sql_by text,
  tolerance_pct real default 1, note text);
create table if not exists notifications(id integer primary key, user text not null, item_id integer, at text,
  text text, read integer default 0, emailed integer default 0, digested integer default 0);
create index if not exists notif_user on notifications(user, read);
create table if not exists meta(key text primary key, value text);
"""
MIGRATIONS = {  # column -> DDL, added when missing (older studio databases)
    'users': {'role': "text default 'contributor'", 'email': 'text', 'notify': "text default 'digest'"},
    'items': {'assignee': 'text', 'approved_by': 'text', 'approved_at': 'text'},
}


def now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S.%f')


def connect(path=None):
    c = sqlite3.connect(path or DB_PATH, check_same_thread=False)
    c.row_factory = sqlite3.Row
    c.executescript(SCHEMA)
    c.execute('pragma journal_mode=wal')
    for table, cols in MIGRATIONS.items():
        have = {r['name'] for r in c.execute(f'pragma table_info({table})')}
        for col, ddl in cols.items():
            if col not in have:
                c.execute(f'alter table {table} add column {col} {ddl}')
    c.execute("update users set role='lead' where is_admin=1 and (role is null or role='contributor')")
    for old, new in OLD_STATUS.items():
        c.execute('update items set status=? where status=?', (new, old))
    if not c.execute("select 1 from meta where key='seed_stages_v1'").fetchone():
        # pass outputs already in the repo are published; templates still need running on the replica (map)
        c.execute("update items set status='published' where created_by='system' and status='define' and kind in ('table','join','report','rule')")
        c.execute("update items set status='map' where created_by='system' and status='define' and kind='template'")
        c.execute("insert into meta values('seed_stages_v1', '1')")
    c.commit()
    return c


def hash_pw(pw, salt=None):
    salt = salt or secrets.token_hex(16)
    return salt + '$' + hashlib.scrypt(pw.encode(), salt=salt.encode(), n=2 ** 14, r=8, p=1).hex()


def check_pw(pw, stored):
    salt = stored.split('$', 1)[0]
    return hmac.compare_digest(hash_pw(pw, salt), stored)


def add_user(c, username, password, name=None, is_admin=False, role=None, email=None):
    role = role or ('lead' if is_admin else 'contributor')
    if role not in ROLES:
        raise HTTPException(400, f'role must be one of {ROLES}')
    c.execute('insert into users(username,name,pw_hash,is_admin,created_at,role,email) values(?,?,?,?,?,?,?)',
              (username, name or username, hash_pw(password), int(is_admin or role == 'lead'), now(), role, email))
    c.commit()


def snapshot(row):
    return json.dumps({k: row[k] for k in ('title', 'body', 'fields', 'status', 'deleted')})


def log(c, user, action, item_id=None, detail=''):
    c.execute('insert into activity(at,user,action,item_id,detail) values(?,?,?,?,?)', (now(), user, action, item_id, detail))


def notify(c, usernames, item_id, text, actor=None):
    for u in sorted(set(usernames) - {actor, None}):
        c.execute('insert into notifications(user,item_id,at,text) values(?,?,?,?)', (u, item_id, now(), text))


def stage_owners(c, row):
    if row['assignee']:
        return [row['assignee']]
    roles = STAGE_OWNERS.get(row['status'], ())
    return [r['username'] for r in c.execute(
        f"select username from users where role in ({','.join('?' * len(roles))})", roles)] if roles else []


def create_item(c, kind, title, body='', fields=None, status='define', user='system'):
    if kind not in KINDS:
        raise HTTPException(400, f'unknown kind {kind}')
    if status not in STAGES:
        status = OLD_STATUS.get(status, 'define')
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


def check_dict(r):
    d = dict(r)
    rv, sv = r['report_value'], r['sql_value']
    if rv is None or sv is None:
        d['diff_pct'], d['result'] = None, 'incomplete'
    else:
        d['diff_pct'] = 0.0 if rv == sv else (abs(sv - rv) / abs(rv) * 100 if rv else 100.0)
        d['result'] = 'match' if d['diff_pct'] <= (r['tolerance_pct'] or 0) else 'mismatch'
    return d


def check_summary(ck):
    if ck['result'] == 'incomplete':
        return 'waiting for the other value'
    return f"{'match' if ck['result'] == 'match' else 'MISMATCH'} ({ck['diff_pct']:.2f}% apart, tolerance {ck['tolerance_pct']}%)"


def warnings_for(c, row):
    """Why an approval is weaker than the ideal (BA approves, someone else ran the SQL, numbers match)."""
    if row['status'] not in ('approved', 'published') or not row['approved_by']:
        return []
    w = []
    approver = c.execute('select role from users where username=?', (row['approved_by'],)).fetchone()
    if not approver or approver['role'] != 'ba':
        w.append(f"Approved by {row['approved_by']} ({approver['role'] if approver else 'unknown'}), not by a BA")
    checks = [check_dict(x) for x in c.execute('select * from checks where item_id=? order by id desc', (row['id'],))]
    if not any(x['result'] == 'match' for x in checks):
        w.append('No number check that matches the report')
    elif row['approved_by'] in {x['sql_by'] for x in checks if x['result'] == 'match'}:
        w.append('Approved by the person who ran the SQL')
    return w


# ---------------------------------------------------------------- email (instant + daily digest)
def send_email(to, subject, body):
    host = os.environ.get('SMTP_HOST')
    if not host or not to:
        return False  # ponytail: no SMTP configured -> in-app inbox only
    msg = EmailMessage()
    msg['From'] = os.environ.get('SMTP_FROM', 'semantic-studio@localhost')
    msg['To'], msg['Subject'] = to, subject
    msg.set_content(body)
    with smtplib.SMTP(host, int(os.environ.get('SMTP_PORT', '587')), timeout=20) as s:
        if os.environ.get('SMTP_TLS', '1') == '1':
            s.starttls()
        if os.environ.get('SMTP_USER'):
            s.login(os.environ['SMTP_USER'], os.environ.get('SMTP_PASSWORD', ''))
        s.send_message(msg)
    return True


def send_instant(c):
    rows = list(c.execute("select n.*, u.email from notifications n join users u on u.username=n.user "
                          "where n.emailed=0 and u.notify='instant' and coalesce(u.email,'')<>''"))
    for n in rows:
        link = f"{STUDIO_URL}/#/item/{n['item_id']}" if n['item_id'] else STUDIO_URL
        if send_email(n['email'], f"[Semantic Studio] {n['text'][:80]}", f"{n['text']}\n\n{link}\n"):
            c.execute('update notifications set emailed=1 where id=?', (n['id'],))
    c.commit()
    return len(rows)


def send_digests(c):
    sent = 0
    for u in list(c.execute("select * from users where notify='digest' and coalesce(email,'')<>''")):
        news = list(c.execute('select * from notifications where user=? and digested=0 order by id', (u['username'],)))
        work = my_work_rows(c, u)
        if not news and not work:
            continue
        lines = [f"Good morning {u['name']},", '', f'{len(work)} item(s) are waiting for you:']
        lines += [f"  - [{w['status']}] {w['title']}  {STUDIO_URL}/#/item/{w['id']}" for w in work[:40]]
        if news:
            lines += ['', 'Since the last digest:'] + [f"  - {n['text']}" for n in news[-60:]]
        lines += ['', f'Open the studio: {STUDIO_URL}/#/inbox']
        if send_email(u['email'], f'[Semantic Studio] {len(work)} waiting for you', '\n'.join(lines)):
            c.execute('update notifications set digested=1 where user=? and digested=0', (u['username'],))
            sent += 1
    c.commit()
    return sent


def mailer_loop(stop):
    """Background thread: instant emails every minute, one digest per day at DIGEST_HOUR (server local time)."""
    c = connect()
    hour = int(os.environ.get('DIGEST_HOUR', '9'))
    while not stop.wait(60):
        try:
            send_instant(c)
            today = datetime.now().strftime('%Y-%m-%d')
            last = c.execute("select value from meta where key='last_digest'").fetchone()
            if datetime.now().hour >= hour and (not last or last['value'] < today):
                send_digests(c)
                c.execute("insert or replace into meta values('last_digest', ?)", (today,))
                c.commit()
        except Exception as e:  # keep the loop alive; the inbox still works
            print('mailer:', e)


@asynccontextmanager
async def lifespan(_app):
    stop = threading.Event()
    if os.environ.get('STUDIO_MAILER', '1') == '1':
        threading.Thread(target=mailer_loop, args=(stop,), daemon=True).start()
    yield
    stop.set()


# ---------------------------------------------------------------- app
app = FastAPI(title='Semantic Studio', lifespan=lifespan)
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
        raise HTTPException(403, 'lead/admin only')
    return u


def me_dict(u, c):
    unread = c.execute('select count(*) from notifications where user=? and read=0', (u['username'],)).fetchone()[0]
    return {'username': u['username'], 'name': u['name'], 'is_admin': bool(u['is_admin']), 'role': u['role'],
            'email': u['email'], 'notify': u['notify'], 'unread': unread, 'waiting': len(my_work_rows(c, u))}


@app.post('/api/login')
def login(response: Response, p: dict = Body(...), c=Depends(db)):
    u = c.execute('select * from users where username=?', (p.get('username', ''),)).fetchone()
    if not u or not check_pw(p.get('password', ''), u['pw_hash']):
        raise HTTPException(401, 'wrong username or password')
    tok = secrets.token_urlsafe(32)
    c.execute('insert into sessions values(?,?,?)', (tok, u['id'], now()))
    c.commit()
    response.set_cookie('sid', tok, httponly=True, samesite='lax', max_age=60 * 60 * 24 * 30)
    return me_dict(u, c)


@app.post('/api/logout')
def logout(request: Request, response: Response, c=Depends(db)):
    c.execute('delete from sessions where token=?', (request.cookies.get('sid'),))
    c.commit()
    response.delete_cookie('sid')
    return {'ok': True}


@app.get('/api/me')
def me(u=Depends(user), c=Depends(db)):
    return me_dict(u, c)


@app.put('/api/me')
def update_me(p: dict = Body(...), u=Depends(user), c=Depends(db)):
    if p.get('notify') and p['notify'] not in NOTIFY:
        raise HTTPException(400, 'notify must be instant, digest or none')
    if p.get('new_password'):
        if not check_pw(p.get('old_password', ''), u['pw_hash']):
            raise HTTPException(400, 'current password is wrong')
        if len(p['new_password']) < 8:
            raise HTTPException(400, 'password must be at least 8 characters')
        c.execute('update users set pw_hash=? where id=?', (hash_pw(p['new_password']), u['id']))
    c.execute('update users set name=?, email=?, notify=? where id=?',
              (p.get('name', u['name']), p.get('email', u['email']), p.get('notify', u['notify']), u['id']))
    c.commit()
    return me_dict(c.execute('select * from users where id=?', (u['id'],)).fetchone(), c)


@app.get('/api/people')
def people(u=Depends(user), c=Depends(db)):
    """Everyone's name and role, for assigning work and @mentions."""
    return [dict(username=r['username'], name=r['name'], role=r['role']) for r in c.execute('select * from users order by name')]


@app.get('/api/users')
def users(u=Depends(admin), c=Depends(db)):
    return [dict(id=r['id'], username=r['username'], name=r['name'], is_admin=bool(r['is_admin']), role=r['role'],
                 email=r['email'], notify=r['notify']) for r in c.execute('select * from users order by username')]


@app.post('/api/users')
def new_user(p: dict = Body(...), u=Depends(admin), c=Depends(db)):
    if len(p.get('password', '')) < 8:
        raise HTTPException(400, 'password must be at least 8 characters')
    try:
        add_user(c, p['username'].strip(), p['password'], p.get('name'), p.get('is_admin', False), p.get('role'), p.get('email'))
    except sqlite3.IntegrityError:
        raise HTTPException(409, 'username taken')
    return {'ok': True}


@app.put('/api/users/{uid}')
def edit_user(uid: int, p: dict = Body(...), u=Depends(admin), c=Depends(db)):
    r = c.execute('select * from users where id=?', (uid,)).fetchone()
    if not r:
        raise HTTPException(404, 'not found')
    role = p.get('role', r['role'])
    if role not in ROLES:
        raise HTTPException(400, f'role must be one of {ROLES}')
    c.execute('update users set role=?, is_admin=?, name=?, email=? where id=?',
              (role, int(role == 'lead' or p.get('is_admin', bool(r['is_admin']))), p.get('name', r['name']), p.get('email', r['email']), uid))
    if p.get('password'):
        if len(p['password']) < 8:
            raise HTTPException(400, 'password must be at least 8 characters')
        c.execute('update users set pw_hash=? where id=?', (hash_pw(p['password']), uid))
    c.commit()
    return {'ok': True}


@app.get('/api/meta')
def meta(u=Depends(user)):
    return {'kinds': KINDS, 'statuses': STAGES, 'stages': STAGES, 'stage_owners': STAGE_OWNERS,
            'roles': ROLES, 'verdicts': VERDICTS, 'notify': NOTIFY}


@app.get('/api/items')
def list_items(kind: str = '', status: str = '', q: str = '', picked: int = 0, deleted: int = 0, flagged: int = 0,
               assignee: str = '', u=Depends(user), c=Depends(db)):
    sql = ("select i.*, (select count(*) from comments where item_id=i.id) n_comments, "
           "(select count(*) from comments where item_id=i.id and resolved=0 and (kind='flag' or verdict in ('needs-fix','delete','question'))) n_flags "
           "from items i where deleted=?")
    args = [deleted]
    for col, val in (('kind', kind), ('status', status), ('assignee', assignee)):
        if val:
            sql += f' and {col}=?'; args.append(val)
    if picked:
        sql += ' and picked=1'
    if q:
        sql += ' and (title like ? or body like ? or fields like ?)'; args += [f'%{q}%'] * 3
    sql += ' order by updated_at desc, id desc'
    rows = [dict(item_dict(r), n_comments=r['n_comments'], n_flags=r['n_flags']) for r in c.execute(sql, args)]
    return [r for r in rows if r['n_flags']] if flagged else rows


def my_work_rows(c, u):
    stages = [s for s, roles in STAGE_OWNERS.items() if u['role'] in roles]
    sql = "select * from items where deleted=0 and status not in ('published','rejected') and (assignee=?"
    args = [u['username']]
    if stages:
        sql += f" or (assignee is null and status in ({','.join('?' * len(stages))}))"
        args += stages
    return list(c.execute(sql + ') order by updated_at desc', args))


@app.get('/api/mywork')
def my_work(u=Depends(user), c=Depends(db)):
    return [item_dict(r) for r in my_work_rows(c, u)]


@app.get('/api/items/{iid}')
def get_item(iid: int, u=Depends(user), c=Depends(db)):
    r = c.execute('select * from items where id=?', (iid,)).fetchone()
    if not r:
        raise HTTPException(404, 'not found')
    d = item_dict(r, full=True)
    d['comments'] = [dict(x) for x in c.execute('select * from comments where item_id=? order by id', (iid,))]
    d['checks'] = [check_dict(x) for x in c.execute('select * from checks where item_id=? order by id desc', (iid,))]
    d['warnings'] = warnings_for(c, r)
    d['owners'] = stage_owners(c, r)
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
    iid = create_item(c, p.get('kind', 'note'), p['title'], p.get('body', ''), p.get('fields'), p.get('status', 'idea'), u['username'])
    row = c.execute('select * from items where id=?', (iid,)).fetchone()
    notify(c, stage_owners(c, row), iid, f"New {row['kind']} for you: {row['title']} (by {u['name']})", u['username'])
    c.commit()
    return {'id': iid}


def apply_update(c, iid, p, u):
    r = c.execute('select * from items where id=?', (iid,)).fetchone()
    if not r:
        raise HTTPException(404, 'not found')
    if p.get('base_updated_at') and p['base_updated_at'] != r['updated_at']:
        raise HTTPException(409, f"{r['updated_by']} changed this at {r['updated_at'][:16]}; reload before saving")
    if 'status' in p and p['status'] not in STAGES:
        raise HTTPException(400, 'unknown stage')
    new = {'title': p.get('title', r['title']), 'body': p.get('body', r['body']),
           'fields': json.dumps(p['fields']) if 'fields' in p else r['fields'],
           'status': p.get('status', r['status']), 'picked': int(p.get('picked', r['picked'])),
           'assignee': p['assignee'] or None if 'assignee' in p else r['assignee']}
    content_changed = any(new[k] != r[k] for k in ('title', 'body', 'fields', 'status'))
    t = now()
    approved = (new['status'] == 'approved' and r['status'] != 'approved')
    c.execute('update items set title=?,body=?,fields=?,status=?,picked=?,assignee=?,updated_by=?,updated_at=?'
              + (',approved_by=?,approved_at=?' if approved else '') + ' where id=?',
              (new['title'], new['body'], new['fields'], new['status'], new['picked'], new['assignee'], u['username'], t)
              + ((u['username'], t) if approved else ()) + (iid,))
    row = c.execute('select * from items where id=?', (iid,)).fetchone()
    if content_changed:
        c.execute('insert into revisions(item_id,at,user,snapshot) values(?,?,?,?)', (iid, t, u['username'], snapshot(row)))
        what = [k for k in ('title', 'body', 'fields', 'status') if new[k] != r[k]]
        log(c, u['username'], 'edited', iid, ', '.join(what) + (f" -> {new['status']}" if 'status' in what else ''))
    elif new['picked'] != r['picked']:
        log(c, u['username'], 'picked' if new['picked'] else 'unpicked', iid)
    if new['status'] != r['status'] or new['assignee'] != r['assignee']:
        who = f" ({row['assignee']})" if row['assignee'] else ''
        notify(c, stage_owners(c, row), iid, f"{u['name']} moved \"{row['title']}\" to {row['status']}{who}", u['username'])
    return row


@app.put('/api/items/{iid}')
def update_item(iid: int, p: dict = Body(...), u=Depends(user), c=Depends(db)):
    row = apply_update(c, iid, p, u)
    c.commit()
    return item_dict(row, full=True)


@app.post('/api/items/{iid}/move')
def move_item(iid: int, p: dict = Body(...), u=Depends(user), c=Depends(db)):
    """Hand an item to the next stage (or back), optionally to a named person, with a note."""
    r = c.execute('select * from items where id=?', (iid,)).fetchone()
    if not r:
        raise HTTPException(404, 'not found')
    stage, note = p.get('stage'), (p.get('note') or '').strip()
    if stage not in STAGES:
        raise HTTPException(400, 'unknown stage')
    backwards = stage != 'rejected' and STAGES.index(stage) < STAGES.index(r['status']) and r['status'] != 'rejected'
    if (backwards or stage == 'rejected') and not note:
        raise HTTPException(400, 'say why when sending back or rejecting')
    if p.get('assignee') and not c.execute('select 1 from users where username=?', (p['assignee'],)).fetchone():
        raise HTTPException(400, 'unknown person')
    row = apply_update(c, iid, {'status': stage, 'assignee': p.get('assignee') or None}, u)
    to = f" to {row['assignee']}" if row['assignee'] else ''
    c.execute('insert into comments(item_id,at,user,kind,text) values(?,?,?,?,?)',
              (iid, now(), u['username'], 'handoff', f"{'Sent back' if backwards else 'Moved'} to {stage}{to}" + (f': {note}' if note else '')))
    mention(c, note, iid, row['title'], u)
    c.commit()
    return {'ok': True, 'warnings': warnings_for(c, row)}


@app.post('/api/items/{iid}/checks')
def add_check(iid: int, p: dict = Body(...), u=Depends(user), c=Depends(db)):
    """Record a number check: the report's value and the SQL's value for one test month."""
    r = c.execute('select * from items where id=?', (iid,)).fetchone()
    if not r:
        raise HTTPException(404, 'not found')
    num = lambda k: None if p.get(k) in (None, '') else float(str(p[k]).replace(',', ''))
    cur = c.execute('insert into checks(item_id,at,user,test_month,report_value,report_source,sql_value,sql_text,sql_by,tolerance_pct,note) '
                    'values(?,?,?,?,?,?,?,?,?,?,?)',
                    (iid, now(), u['username'], p.get('test_month'), num('report_value'), p.get('report_source'),
                     num('sql_value'), p.get('sql_text'), u['username'] if num('sql_value') is not None else None,
                     num('tolerance_pct') if num('tolerance_pct') is not None else 1.0, p.get('note')))
    ck = check_dict(c.execute('select * from checks where id=?', (cur.lastrowid,)).fetchone())
    txt = f"{u['name']} checked \"{r['title']}\" for {ck['test_month'] or '?'}: {check_summary(ck)}"
    log(c, u['username'], 'checked', iid, ck['result'])
    notify(c, stage_owners(c, r), iid, txt, u['username'])
    c.commit()
    return ck


@app.put('/api/checks/{cid}')
def complete_check(cid: int, p: dict = Body(...), u=Depends(user), c=Depends(db)):
    """Fill in the other half of a check (e.g. the engineer adds the SQL value to the BA's report value)."""
    r = c.execute('select * from checks where id=?', (cid,)).fetchone()
    if not r:
        raise HTTPException(404, 'not found')
    num = lambda k, old: old if p.get(k) in (None, '') else float(str(p[k]).replace(',', ''))
    sql_value = num('sql_value', r['sql_value'])
    c.execute('update checks set report_value=?, report_source=?, sql_value=?, sql_text=?, sql_by=?, tolerance_pct=?, test_month=? where id=?',
              (num('report_value', r['report_value']), p.get('report_source', r['report_source']), sql_value,
               p.get('sql_text', r['sql_text']), u['username'] if p.get('sql_value') not in (None, '') else r['sql_by'],
               num('tolerance_pct', r['tolerance_pct']), p.get('test_month', r['test_month']), cid))
    ck = check_dict(c.execute('select * from checks where id=?', (cid,)).fetchone())
    item = c.execute('select * from items where id=?', (r['item_id'],)).fetchone()
    log(c, u['username'], 'checked', r['item_id'], ck['result'])
    notify(c, stage_owners(c, item) + [r['user']], r['item_id'], f"{u['name']} updated the check on \"{item['title']}\": {check_summary(ck)}", u['username'])
    c.commit()
    return ck


def mention(c, text, iid, title, u):
    names = {m.lower() for m in re.findall(r'@([\w.-]+)', text or '')}
    if names:
        found = [r['username'] for r in c.execute('select username from users') if r['username'].lower() in names]
        notify(c, found, iid, f"{u['name']} mentioned you on \"{title}\": {text[:140]}", u['username'])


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
    return f"# {s['title']}\nstage: {s['status']}\n" + ''.join(f'{k}: {v}\n' for k, v in f.items()) + '\n' + s['body'] + '\n'


@app.post('/api/items/{iid}/revisions/{rid}/restore')
def restore_revision(iid: int, rid: int, u=Depends(user), c=Depends(db)):
    r = c.execute('select snapshot from revisions where id=? and item_id=?', (rid, iid)).fetchone()
    if not r:
        raise HTTPException(404, 'revision not found')
    s = json.loads(r['snapshot'])
    return update_item(iid, {'title': s['title'], 'body': s['body'], 'fields': json.loads(s['fields'])}, u, c)


@app.post('/api/items/{iid}/comments')
def add_comment(iid: int, p: dict = Body(...), u=Depends(user), c=Depends(db)):
    kind = p.get('kind', 'comment')
    verdict = p.get('verdict') or None
    if kind not in ('comment', 'flag', 'verdict') or (verdict and verdict not in VERDICTS):
        raise HTTPException(400, 'bad comment')
    if not (p.get('text', '').strip() or verdict):
        raise HTTPException(400, 'empty comment')
    item = c.execute('select * from items where id=?', (iid,)).fetchone()
    if not item:
        raise HTTPException(404, 'not found')
    c.execute('insert into comments(item_id,at,user,kind,verdict,text) values(?,?,?,?,?,?)',
              (iid, now(), u['username'], kind, verdict, p.get('text', '')))
    log(c, u['username'], {'flag': 'flagged', 'verdict': 'verdict'}.get(kind, 'commented'), iid, verdict or p.get('text', '')[:80])
    label = {'flag': 'flagged', 'verdict': f'said "{verdict}" on'}.get(kind, 'commented on')
    notify(c, [item['assignee'], item['created_by']] + (stage_owners(c, item) if kind != 'comment' else []), iid,
           f"{u['name']} {label} \"{item['title']}\": {p.get('text', '')[:140]}", u['username'])
    mention(c, p.get('text', ''), iid, item['title'], u)
    c.commit()
    return {'ok': True}


@app.put('/api/comments/{cid}')
def resolve_comment(cid: int, p: dict = Body(...), u=Depends(user), c=Depends(db)):
    c.execute('update comments set resolved=? where id=?', (int(p.get('resolved', 1)), cid))
    row = c.execute('select item_id from comments where id=?', (cid,)).fetchone()
    log(c, u['username'], 'resolved' if p.get('resolved', 1) else 'reopened', row and row['item_id'])
    c.commit()
    return {'ok': True}


@app.get('/api/inbox')
def inbox(u=Depends(user), c=Depends(db)):
    rows = [dict(r) for r in c.execute('select n.*, i.title, i.kind from notifications n left join items i on i.id=n.item_id '
                                      'where n.user=? order by n.id desc limit 200', (u['username'],))]
    return {'notifications': rows, 'waiting': [item_dict(r) for r in my_work_rows(c, u)]}


@app.post('/api/inbox/read')
def inbox_read(p: dict = Body(default={}), u=Depends(user), c=Depends(db)):
    ids = p.get('ids')
    if ids:
        c.execute(f"update notifications set read=1 where user=? and id in ({','.join('?' * len(ids))})", [u['username'], *ids])
    else:
        c.execute('update notifications set read=1 where user=?', (u['username'],))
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
def export(picked: int = 1, approved: int = 0, flagged: int = 0, since: str = '', u=Depends(user), c=Depends(db)):
    ids = set()
    if picked:
        ids |= {r['id'] for r in c.execute('select id from items where picked=1')}
    if approved:
        ids |= {r['id'] for r in c.execute("select id from items where status='approved' and deleted=0")}
    if flagged:
        ids |= {r['item_id'] for r in c.execute("select item_id from comments where resolved=0 and (kind='flag' or verdict in ('needs-fix','delete','question'))")}
    if since:
        ids |= {r['item_id'] for r in c.execute('select item_id from activity where at>=? and item_id is not null', (since,))}
    scope = [s for s, on in (('picked', picked), ('approved', approved), ('flagged', flagged), (f'changed since {since}', since)) if on]
    out = ['# Semantic Studio export', '', f'Exported {now()[:16]} UTC by {u["username"]}. Scope: {", ".join(scope) or "nothing"}. {len(ids)} items.', '']
    for r in c.execute(f'select * from items where id in ({",".join("?" * len(ids))}) order by status, kind, title', list(ids)) if ids else []:
        f = json.loads(r['fields'])
        out += [f"## [{r['kind']}] {r['title']}", '',
                f"id {r['id']} · stage **{r['status']}**{' · DELETED' if r['deleted'] else ''}{' · picked' if r['picked'] else ''}"
                f"{' · approved by ' + r['approved_by'] if r['approved_by'] else ''} · last edit {r['updated_by']} {r['updated_at'][:16]}", '']
        out += [f'> ⚠ {w}' for w in warnings_for(c, r)] + ([''] if warnings_for(c, r) else [])
        out += [f'- **{k}**: {v}' for k, v in f.items() if k != 'columns' and v not in ('', None)] + ['']
        if r['body'].strip():
            out += ['### Content', '', r['body'].strip(), '']
        cks = [check_dict(x) for x in c.execute('select * from checks where item_id=? order by id', (r['id'],))]
        if cks:
            out += ['### Number checks', '', '| Month | Report value | Source | SQL value | Diff % | Tolerance % | Result | By |', '|---|---|---|---|---|---|---|---|']
            pct = lambda v: '' if v is None else f'{v:.2f}'
            out += [f"| {k['test_month']} | {k['report_value']} | {k['report_source'] or ''} | {k['sql_value']} | "
                    f"{pct(k['diff_pct'])} | {k['tolerance_pct']} | {k['result']} | {k['user']}/{k['sql_by'] or ''} |" for k in cks] + ['']
            sqls = [k for k in cks if k['sql_text']]
            if sqls:
                out += ['SQL used in the latest check:', '', '```sql', sqls[-1]['sql_text'].strip(), '```', '']
        first = c.execute('select snapshot from revisions where item_id=? order by id limit 1', (r['id'],)).fetchone()
        if first:
            diff = ''.join(difflib.unified_diff(as_text(json.loads(first['snapshot'])).splitlines(True),
                                                as_text(dict(r)).splitlines(True), 'original', 'now', n=1))
            if diff:
                out += ['### Changes since it was created', '', '```diff', diff.rstrip(), '```', '']
        cs = list(c.execute('select * from comments where item_id=? order by id', (r['id'],)))
        if cs:
            out += ['### Discussion and handoffs', '']
            out += [f"- {x['at'][:16]} **{x['user']}** {x['kind']}{' [' + x['verdict'] + ']' if x['verdict'] else ''}"
                    f"{' (resolved)' if x['resolved'] else ''}: {x['text']}" for x in cs] + ['']
    return '\n'.join(out)


@app.get('/')
def index():
    return FileResponse(STATIC / 'index.html')


app.mount('/static', StaticFiles(directory=STATIC), name='static')
