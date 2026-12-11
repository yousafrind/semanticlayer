"""End-to-end check of the studio API and workflow: python3 studio/test_app.py"""
import os
import sqlite3
import sys
import tempfile

os.environ['STUDIO_DB'] = tempfile.mktemp(suffix='.db')
os.environ['STUDIO_MAILER'] = '0'
sys.path.insert(0, os.path.dirname(__file__))
from fastapi.testclient import TestClient  # noqa: E402

import app as studio  # noqa: E402

# --- fake SMTP: collect mails instead of sending
SENT = []


class FakeSMTP:
    def __init__(self, *a, **k): pass
    def __enter__(self): return self
    def __exit__(self, *a): pass
    def starttls(self): pass
    def login(self, *a): pass
    def send_message(self, m): SENT.append((m['To'], m['Subject'], m.get_content()))


studio.smtplib.SMTP = FakeSMTP
os.environ['SMTP_HOST'] = 'mail.test'

db = studio.db()
studio.add_user(db, 'ana', 'password123', 'Ana', role='ba', email='ana@x')
studio.add_user(db, 'eng', 'password123', 'Eli', role='engineer', email='eng@x')
studio.add_user(db, 'boss', 'password123', 'Boss', role='lead', email='boss@x')
studio.add_user(db, 'sam', 'password123', 'Sam', role='contributor')
db.execute("update users set notify='instant' where username='eng'")
db.commit()


def client(name):
    c = TestClient(studio.app)
    assert c.post('/api/login', json={'username': name, 'password': 'password123'}).status_code == 200
    return c


sam, ana, eng, boss = client('sam'), client('ana'), client('eng'), client('boss')
assert TestClient(studio.app).get('/api/items').status_code == 401
assert sam.post('/api/users', json={'username': 'x', 'password': 'password123'}).status_code == 403

# 1. idea from a contributor lands with the BA
iid = sam.post('/api/items', json={'kind': 'metric', 'title': 'Net sales'}).json()['id']
assert ana.get(f'/api/items/{iid}').json()['status'] == 'idea'
assert iid in [w['id'] for w in ana.get('/api/mywork').json()]
assert ana.get('/api/me').json()['unread'] == 1

# 2. BA defines and hands to the engineer by name
ana.put(f'/api/items/{iid}', json={'body': 'gross - trade discount - returns', 'status': 'define'})
assert ana.post(f'/api/items/{iid}/move', json={'stage': 'map', 'assignee': 'eng', 'note': 'MIS Nov = 41.2M'}).status_code == 200
assert [w['id'] for w in eng.get('/api/mywork').json()] == [iid]
assert iid not in [w['id'] for w in ana.get('/api/mywork').json()]

# 3. sending back needs a reason
assert eng.post(f'/api/items/{iid}/move', json={'stage': 'define'}).status_code == 400

# 4. engineer records the SQL number, BA adds the report number
ck = eng.post(f'/api/items/{iid}/checks', json={'test_month': '2026-11', 'sql_value': '40,900,000', 'sql_text': 'select 1'}).json()
assert ck['result'] == 'incomplete'
ck = ana.put(f"/api/checks/{ck['id']}", json={'report_value': 41200000, 'report_source': 'MIS Excel', 'tolerance_pct': 1}).json()
assert ck['result'] == 'match' and round(ck['diff_pct'], 2) == 0.73
bad = eng.post(f'/api/items/{iid}/checks', json={'test_month': '2026-10', 'report_value': 100, 'sql_value': 95}).json()
assert bad['result'] == 'mismatch'

# 5. handoff to check, @mention, then the engineer approves his own SQL -> warnings, not blocked
eng.post(f'/api/items/{iid}/move', json={'stage': 'check', 'note': '@boss FYI'})
assert any('mentioned you' in n['text'] for n in boss.get('/api/inbox').json()['notifications'])
r = eng.post(f'/api/items/{iid}/move', json={'stage': 'approved'}).json()
assert r['warnings'] == ['Approved by eng (engineer), not by a BA', 'Approved by the person who ran the SQL']
assert any('Net sales' in w['title'] for w in boss.get('/api/mywork').json())

# 6. BA approval of an item whose SQL someone else ran -> clean
i2 = ana.post('/api/items', json={'kind': 'metric', 'title': 'Active outlets', 'status': 'check'}).json()['id']
eng.post(f'/api/items/{i2}/checks', json={'test_month': '2026-11', 'report_value': 10, 'sql_value': 10})
assert ana.post(f'/api/items/{i2}/move', json={'stage': 'approved'}).json()['warnings'] == []
i3 = ana.post('/api/items', json={'kind': 'metric', 'title': 'No check', 'status': 'check'}).json()['id']
assert ana.post(f'/api/items/{i3}/move', json={'stage': 'approved'}).json()['warnings'] == ['No number check that matches the report']

# 7. export of approved items carries checks, SQL and warnings
x = boss.get('/api/export?picked=0&approved=1').text
assert '[metric] Net sales' in x and '| 2026-11 | 41200000.0 | MIS Excel |' in x and 'not by a BA' in x and 'select 1' in x

# 8. edits: conflict, history restore, delete/restore, backlinks, graph
it = ana.get(f'/api/items/{iid}').json()
assert ana.put(f'/api/items/{iid}', json={'body': 'v3', 'base_updated_at': '2000-01-01'}).status_code == 409
n = sam.post('/api/items', json={'title': 'idea', 'body': 'see [[Net sales]]'}).json()['id']
assert n in [b['id'] for b in ana.get(f'/api/items/{iid}').json()['backlinks']]
sam.delete(f'/api/items/{n}')
assert n in [i['id'] for i in sam.get('/api/items?deleted=1').json()]
assert sam.get('/api/graph').status_code == 200

# 9. email: instant for eng, digest for ana/boss, none for sam (no email)
studio.send_instant(db)
assert SENT and all(to == 'eng@x' for to, _, _ in SENT)
SENT.clear()
assert studio.send_digests(db) == 2 and sorted(to for to, _, _ in SENT) == ['ana@x', 'boss@x']
assert 'waiting for you' in SENT[0][1]
SENT.clear()
assert studio.send_digests(db) in (0, 1, 2) and not any('Since the last digest' in b for _, _, b in SENT)

# 10. profile and roles
assert ana.put('/api/me', json={'notify': 'instant'}).json()['notify'] == 'instant'
assert ana.put('/api/me', json={'new_password': 'newpassword1', 'old_password': 'wrong'}).status_code == 400
uid = [u for u in boss.get('/api/users').json() if u['username'] == 'sam'][0]['id']
assert boss.put(f'/api/users/{uid}', json={'role': 'reviewer'}).status_code == 200
assert ana.put(f'/api/users/{uid}', json={'role': 'lead'}).status_code == 403

# 11. an old (pre-workflow) database migrates on start
old = tempfile.mktemp(suffix='.db')
o = sqlite3.connect(old)
o.executescript("create table users(id integer primary key, username text unique not null, name text, pw_hash text not null,"
                " is_admin integer default 0, created_at text);"
                "create table items(id integer primary key, kind text not null, title text not null, body text default '',"
                " fields text default '{}', status text default 'draft', picked integer default 0, deleted integer default 0,"
                " created_by text, created_at text, updated_by text, updated_at text);"
                "insert into users(username,pw_hash,is_admin) values('a','x',1);"
                "insert into items(kind,title,status) values('note','n','draft'),('note','m','agreed');")
o.commit(); o.close()
m = studio.connect(old)
assert m.execute("select role from users").fetchone()[0] == 'lead'
assert [r[0] for r in m.execute('select status from items order by id')] == ['define', 'approved']
print('ok')
