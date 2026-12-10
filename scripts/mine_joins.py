"""Pass 1: mine GSSM join conditions from the report-server procedures.

For each procedure: map aliases to tables (FROM/JOIN t [AS] a), find every
`x.col = y.col` equality, resolve both sides to real GSSM tables and columns
(checked against the live schema), and count how many procedures use each join.

usage: mine_joins.py PROCEDURE_DIR SEMANTIC_RAW_DB OUT_CSV
"""
import csv
import os
import re
import sqlite3
import sys
from collections import defaultdict

# ponytail: regex, not a T-SQL parser. Misses joins hidden in views/functions and
# EXEC'd strings built across variables; fine because only joins backed by several
# procedures are used downstream.
REF = re.compile(r'\b(?:FROM|JOIN)\s+(?:\[?\w+\]?\.){0,2}\[?(\w+)\]?(?:\s+(?:AS\s+)?(?!ON\b|WITH\b|WHERE\b|INNER\b|LEFT\b|RIGHT\b|FULL\b|CROSS\b|OUTER\b|JOIN\b|GROUP\b|ORDER\b|UNION\b)\[?(\w+)\]?)?', re.I)
EQ = re.compile(r'\[?(\w+)\]?\.\[?(\w+)\]?\s*=\s*\[?(\w+)\]?\.\[?(\w+)\]?')
COMMENT = re.compile(r'--[^\n]*|/\*.*?\*/', re.S)


def load_schema(db):
    c = sqlite3.connect(db)
    cols = defaultdict(dict)  # table_lower -> {col_lower: (Table, Col, is_pk)}
    for t, col, pk in c.execute("select table_name, column_name, is_primary_key from raw_columns where source_system='gssm'"):
        cols[t.lower()][col.lower()] = (t, col, pk == 'true')
    return cols


def joins_in(sql, cols):
    sql = COMMENT.sub('', sql)
    alias = defaultdict(set)
    for table, al in REF.findall(sql):
        if table.lower() in cols:
            alias[table.lower()].add(table.lower())
            if al:
                alias[al.lower()].add(table.lower())
    found = set()
    for a1, c1, a2, c2 in EQ.findall(sql):
        s1 = resolve(alias.get(a1.lower(), ()), c1, cols)
        s2 = resolve(alias.get(a2.lower(), ()), c2, cols)
        if s1 and s2 and s1[0] != s2[0]:
            found.add(tuple(sorted([s1, s2])))
    return found


def resolve(tables, col, cols):
    hits = [cols[t][col.lower()] for t in tables if col.lower() in cols[t]]
    return hits[0] if len(hits) == 1 else None  # ambiguous alias -> skip


def main(proc_dir, db, out):
    cols = load_schema(db)
    uses = defaultdict(set)
    for f in sorted(os.listdir(proc_dir)):
        text = open(os.path.join(proc_dir, f), errors='ignore').read()
        name = re.search(r'Procedure\s*:\s*(\S+)', text, re.I)
        for j in joins_in(text, cols):
            uses[j].add(name.group(1) if name else f)
    with open(out, 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['from_table', 'from_column', 'to_table', 'to_column', 'procedures', 'example_procedures'])
        rows = []
        for (a, b), procs in uses.items():
            # 'to' is the side whose column is the primary key (the "one" side)
            if a[2] and not b[2]:
                a, b = b, a
            rows.append([a[0], a[1], b[0], b[1], len(procs), ';'.join(sorted(procs)[:3])])
        rows.sort(key=lambda r: (-r[4], r[0], r[2]))
        w.writerows(rows)
    print(f'{len(rows)} distinct joins, {sum(1 for r in rows if r[4] >= 3)} used by 3+ procedures -> {out}')


def _selfcheck():
    cols = {'outletsale': {'routeid': ('OutletSale', 'RouteId', False)},
            'routemaster': {'routeid': ('RouteMaster', 'RouteId', True)}}
    sql = "select 1 from OutletSale os with(nolock) inner join RouteMaster rm on os.RouteId = rm.routeid -- x.a = y.b"
    assert joins_in(sql, cols) == {(('OutletSale', 'RouteId', False), ('RouteMaster', 'RouteId', True))}


if __name__ == '__main__':
    _selfcheck()
    main(*sys.argv[1:4])
