"""One end-to-end check of the API: python3 studio/test_app.py"""
import os
import sys
import tempfile

os.environ['STUDIO_DB'] = tempfile.mktemp(suffix='.db')
sys.path.insert(0, os.path.dirname(__file__))
from fastapi.testclient import TestClient  # noqa: E402

import app as studio  # noqa: E402

c = TestClient(studio.app)
db = studio.db()
studio.add_user(db, 'ana', 'password123')
studio.add_user(db, 'boss', 'password123', is_admin=True)

assert c.get('/api/items').status_code == 401
assert c.post('/api/login', json={'username': 'ana', 'password': 'nope'}).status_code == 401
assert c.post('/api/login', json={'username': 'ana', 'password': 'password123'}).status_code == 200
assert c.post('/api/users', json={'username': 'x', 'password': 'password123'}).status_code == 403  # not admin

t = c.post('/api/items', json={'kind': 'table', 'title': 'OutletSale', 'fields': {'reports': 156}}).json()['id']
n = c.post('/api/items', json={'kind': 'note', 'title': 'Net sales idea', 'body': 'Uses [[OutletSale]]'}).json()['id']
assert c.get(f'/api/items/{n}').json()['status'] == 'idea'
assert [b['id'] for b in c.get(f'/api/items/{t}').json()['backlinks']] == [n]
assert c.get('/api/resolve?title=outletsale').json()['id'] == t

it = c.get(f'/api/items/{n}').json()
assert c.put(f'/api/items/{n}', json={'body': 'v2', 'base_updated_at': it['updated_at']}).status_code == 200
stale = c.put(f'/api/items/{n}', json={'body': 'v3', 'base_updated_at': '2000-01-01 00:00:00'})
assert stale.status_code == 409, 'concurrent edit must be refused'
revs = c.get(f'/api/items/{n}/revisions').json()
assert len(revs) == 2 and '+v2' in revs[0]['diff']
c.post(f'/api/items/{n}/revisions/{revs[1]["id"]}/restore')
assert c.get(f'/api/items/{n}').json()['body'] == 'Uses [[OutletSale]]'

c.post(f'/api/items/{t}/comments', json={'kind': 'verdict', 'verdict': 'needs-fix', 'text': 'PK is wrong'})
assert [i['id'] for i in c.get('/api/items?flagged=1').json()] == [t]
c.put(f'/api/items/{n}', json={'picked': 1})
c.delete(f'/api/items/{n}')
assert n not in [i['id'] for i in c.get('/api/items').json()]
assert n in [i['id'] for i in c.get('/api/items?deleted=1').json()]
c.post(f'/api/items/{n}/restore')

j = c.post('/api/items', json={'kind': 'join', 'title': 'self', 'fields': {'from_table': 'OutletSale', 'to_table': 'OutletSale'}})
g = c.get('/api/graph').json()
assert len(g['nodes']) == 1 and len(g['edges']) == 1

x = c.get('/api/export?picked=1&flagged=1').text
assert '[note] Net sales idea' in x and '[table] OutletSale' in x and 'needs-fix' in x
assert c.get('/api/activity').json()[0]['user'] == 'ana'
print('ok')
