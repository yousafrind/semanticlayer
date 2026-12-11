"""Admin commands for Semantic Studio.

  python studio/manage.py adduser USERNAME [--name "Full Name"] [--role ba|engineer|reviewer|lead|contributor] [--email a@b]
  python studio/manage.py digest   send the daily digest emails now (the server also sends them daily at DIGEST_HOUR)
  python studio/manage.py seed     add pass outputs from this repo that the studio does not have yet (rerun after each pass)
"""
import argparse
import getpass
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from app import add_user, connect, create_item as _create, send_digests  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
MODEL = REPO / 'subject/semantic_models/gssm_sql_server_replica/gssm_core.yml'


def seed(c):
    """Add every pass output that is not in the studio yet (matched on type + title). Safe to rerun after each pass."""
    have = {(r[0], r[1]) for r in c.execute('select kind, title from items')}
    added = Counter()

    def create_item(_c, kind, title, body='', fields=None):
        if (kind, title) not in have:
            # pass outputs are already Datus files (published); templates still need running on the replica (map)
            _create(_c, kind, title, body, fields, 'map' if kind == 'template' else 'published')
            have.add((kind, title))
            added[kind] += 1

    m = yaml.safe_load(MODEL.read_text())['semantic_model'][0]
    rels = m['relationships']
    for d in m['datasets']:
        name = d['name']
        reports = int(re.search(r'Read by (\d+)', d['description']).group(1))
        own = any(f['name'].lower() == 'businessid' for f in d['fields'])
        bt = re.search(r'join (\w+) on its key', d['description'])
        scope = 'own businessId column' if own else (f'via {bt.group(1)}' if bt else '')
        cols = ['| Column | Role |', '|---|---|'] + [
            f"| {f['name']} | {'date/time' if (f.get('dimension') or {}).get('is_time') else 'attribute' if 'dimension' in f else 'number'} |"
            for f in d['fields']]
        mine = [r for r in rels if name in (r['from'], r['to'])][:12]
        er = ['```mermaid', 'erDiagram'] + [
            f"    {r['to']} ||--o{{ {r['from']} : \"{r['from_columns'][0]}\"" for r in mine] + ['```'] if mine else []
        body = '\n'.join([d['description'], '', '## Joins', ''] + (er or ['No known joins.']) + ['', '## Columns', ''] + cols)
        create_item(c, 'table', name, body, {'source': d['source'], 'primary_key': ', '.join(d.get('primary_key', [])),
                                             'business_scope': scope, 'reports': reports, 'columns': len(d['fields'])})
    for r in rels:
        n = int(re.search(r'Used in (\d+)', r['description']).group(1))
        create_item(c, 'join', f"{r['from']}.{r['from_columns'][0]} → {r['to']}.{r['to_columns'][0]}",
                    f"A row in [[{r['from']}]] belongs to a row in [[{r['to']}]].\n\n{r['description']}",
                    {'from_table': r['from'], 'from_column': r['from_columns'][0], 'to_table': r['to'],
                     'to_column': r['to_columns'][0], 'reports': n})
    create_item(c, 'rule', 'Department guide (AGENTS.md)', (REPO / 'AGENTS.md').read_text(), {'source_file': 'AGENTS.md'})
    for f in sorted((REPO / 'knowledge').glob('*.md')):
        if f.name == 'gssm-report-catalogue.md':
            continue
        text = f.read_text()
        create_item(c, 'rule', text.splitlines()[0].lstrip('# ').strip(), text, {'source_file': f'knowledge/{f.name}'})
    area = None
    for line in (REPO / 'knowledge/gssm-report-catalogue.md').read_text().splitlines():
        if line.startswith('## '):
            area = re.sub(r' \(\d+\)$', '', line[3:])
        elif line.startswith('| ') and not line.startswith('| Report') and area:
            cells = [x.strip() for x in line.strip('|').split('|')]
            create_item(c, 'report', cells[0], '', {'procedure': cells[1].strip('`'), 'area': area, 'parameters': cells[2],
                                                    'main_tables': cells[3], 'notes': cells[4]})
    for f in sorted((REPO / 'templates').glob('*.j2')):
        text = f.read_text()
        notes = [ln[2:].strip() for ln in text.splitlines() if ln.startswith('--')]
        sql = '\n'.join(ln for ln in text.splitlines() if not ln.startswith('--'))
        report = re.search(r'GSSM report (\w+)', text)
        create_item(c, 'template', notes[0], ''.join('- ' + n + '\n' for n in notes[1:]) + '\n```sql\n' + sql.strip() + '\n```',
                    {'file': f'templates/{f.name}', 'source_report': report.group(1) if report else '',
                     'parameters': ', '.join(dict.fromkeys(re.findall(r'{{\s*(\w+)\s*}}', text)))})
    c.commit()
    print('added', dict(added) or 'nothing new')


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('adduser')
    a.add_argument('username')
    a.add_argument('--name')
    a.add_argument('--admin', action='store_true', help='same as --role lead')
    a.add_argument('--role', choices=['contributor', 'ba', 'engineer', 'reviewer', 'lead'])
    a.add_argument('--email')
    sub.add_parser('digest', help='send the daily digest emails now')
    sub.add_parser('seed')
    args = p.parse_args()
    c = connect()
    if args.cmd == 'adduser':
        pw = os.environ.get('STUDIO_PASSWORD') or getpass.getpass('Password (8+ characters): ')
        if len(pw) < 8:
            sys.exit('password must be at least 8 characters')
        add_user(c, args.username, pw, args.name, args.admin, args.role, args.email)
        print('added', args.username)
    elif args.cmd == 'seed':
        seed(c)
    elif args.cmd == 'digest':
        print('digests sent:', send_digests(c))


if __name__ == '__main__':
    main()
