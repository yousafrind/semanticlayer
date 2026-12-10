"""Admin commands for Semantic Studio.

  python studio/manage.py adduser USERNAME [--name "Full Name"] [--admin]   (asks for the password)
  python studio/manage.py seed [--force]     load passes 1-3 from this repo (once, into an empty studio)
"""
import argparse
import getpass
import json
import os
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from app import add_user, connect, create_item  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
MODEL = REPO / 'subject/semantic_models/gssm_sql_server_replica/gssm_core.yml'


def seed(c):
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
    c.commit()
    print(dict(c.execute('select kind, count(*) from items group by kind').fetchall()))


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('adduser')
    a.add_argument('username')
    a.add_argument('--name')
    a.add_argument('--admin', action='store_true')
    s = sub.add_parser('seed')
    s.add_argument('--force', action='store_true')
    args = p.parse_args()
    c = connect()
    if args.cmd == 'adduser':
        pw = os.environ.get('STUDIO_PASSWORD') or getpass.getpass('Password (8+ characters): ')
        if len(pw) < 8:
            sys.exit('password must be at least 8 characters')
        add_user(c, args.username, pw, args.name, args.admin)
        print('added', args.username)
    elif args.cmd == 'seed':
        if c.execute('select count(*) from items').fetchone()[0] and not args.force:
            sys.exit('studio already has items; use --force to add the seed again')
        seed(c)


if __name__ == '__main__':
    main()
