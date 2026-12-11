"""Pass 2: GSSM semantic model built from what the reports actually use.

Datasets   = GSSM tables read by MIN_PROCS+ report procedures (change-tracking copies excluded)
Fields     = live columns of those tables (binary columns dropped)
Relations  = pass 1 joins used by MIN_PROCS+ procedures, both ends in the model
Metrics    = none yet (pass 6; each must reproduce a report number first)

usage: build_gssm_model.py PROCEDURE_DIR SEMANTIC_RAW_DB JOINS_CSV OUT_YML
"""
import csv
import os
import re
import sqlite3
import sys
from collections import defaultdict

import yaml

from mine_joins import COMMENT, REF, load_schema

MIN_PROCS = 3
FACT_TYPES = {'decimal', 'float', 'numeric', 'money'}
TIME_TYPES = {'date', 'datetime', 'datetime2', 'smalldatetime'}
SKIP_TYPES = {'binary', 'varbinary', 'xml', 'sql_variant', 'sysname'}
SECRET = re.compile(r'passw|pwd|^pin$|token|secret|otp', re.I)  # never expose credential columns to the agent
QTY = re.compile(r'qty|quantity|amount|amt|price|value|rate|total|cases|units|ltr|litre|weight|discount', re.I)


def table_usage(proc_dir, cols):
    used = defaultdict(set)
    for f in sorted(os.listdir(proc_dir)):
        text = open(os.path.join(proc_dir, f), errors='ignore').read()
        report = re.search(r'Report Name\s*:\s*(.+)', text, re.I)
        for table, _ in REF.findall(COMMENT.sub('', text)):
            t = table.lower()
            if t in cols and not t.endswith('_ct'):
                used[t].add(report.group(1).strip() if report else f)
    return used


def field(name, dtype):
    f = {'name': name, 'expression': {'dialects': [{'dialect': 'ANSI_SQL', 'expression': name}]}}
    if dtype in TIME_TYPES:
        f['dimension'] = {'is_time': True}
    elif dtype in FACT_TYPES or (dtype in {'int', 'bigint', 'smallint', 'tinyint'} and QTY.search(name) and not name.lower().endswith('id')):
        pass  # fact: no dimension key, same as the existing Data Wiz models
    else:
        f['dimension'] = {}
    return f


def build(proc_dir, db, joins_csv):
    cols = load_schema(db)
    c = sqlite3.connect(db)
    used = {t: r for t, r in table_usage(proc_dir, cols).items() if len(r) >= MIN_PROCS}
    bt = {t[:-3]: cols[t] for t in cols if t.endswith('_bt')}  # distribution_bt -> distribution

    datasets = []
    for t in sorted(used, key=lambda t: (-len(used[t]), t)):
        real = next(iter(cols[t].values()))[0]
        rows = c.execute("select column_name, data_type, is_primary_key from raw_columns "
                         "where source_system='gssm' and table_name=? order by ordinal_position", (real,)).fetchall()
        reports = sorted(used[t])
        desc = f"Read by {len(reports)} GSSM reports, e.g. {', '.join(reports[:4])}."
        if t in bt:
            btname = next(iter(bt[t].values()))[0]
            desc += (f" Business scope is NOT a column here: join {btname} on its key and filter "
                     f"{btname}.businessId = @businessId, usually with {btname}.status = 1 "
                     f"(see knowledge/gssm-business-scope.md).")
        ds = {'name': real, 'source': real, 'description': desc,
              'fields': [field(n, d) for n, d, _ in rows if d not in SKIP_TYPES and not SECRET.search(n)]}
        pk = [n for n, _, p in rows if p == 'true']
        if pk:
            ds['primary_key'] = pk
        datasets.append(ds)

    names = {d['name'] for d in datasets}
    rels, seen = [], set()
    for r in csv.DictReader(open(joins_csv)):
        if int(r['procedures']) < MIN_PROCS or r['from_table'] not in names or r['to_table'] not in names:
            continue
        name = f"{r['from_table']}_{r['from_column']}_to_{r['to_table']}_{r['to_column']}"
        if name in seen:
            continue
        seen.add(name)
        rels.append({'name': name, 'from': r['from_table'], 'to': r['to_table'],
                     'from_columns': [r['from_column']], 'to_columns': [r['to_column']],
                     'description': f"Used in {r['procedures']} GSSM report procedures, e.g. {r['example_procedures'].replace(';', ', ')}."})

    model = {'name': 'gssm_core',
             'description': 'GSSM (field sales and distribution, SQL Server replica): the tables and joins '
                            'that the production report-server procedures actually use.',
             'ai_context': {'instructions':
                            'Built from the 363 GSSM report-server procedures and the live schema. '
                            'Relationships are joins used by 3+ production reports, not guesses from column names. '
                            'Business scope (1 = GSSM, 2 = Kreamy, table businessTypes) comes from the *_BT bridge tables joined with businessId = @businessId; '
                            'most tables have no businessId column of their own. T-SQL dialect (TOP, GETDATE()). '
                            'No metrics yet: compute from reference SQL until verified metrics are added.'},
             'datasets': datasets, 'relationships': rels, 'metrics': []}
    return {'version': '0.2.0.dev0', 'semantic_model': [model]}


if __name__ == '__main__':
    out = sys.argv[4]
    doc = build(*sys.argv[1:4])
    m = doc['semantic_model'][0]
    with open(out, 'w') as fh:
        yaml.safe_dump(doc, fh, sort_keys=False, allow_unicode=True, width=110)
    print(f"{len(m['datasets'])} datasets, {sum(len(d['fields']) for d in m['datasets'])} fields, "
          f"{len(m['relationships'])} relationships -> {out}")
