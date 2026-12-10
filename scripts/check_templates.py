"""Pass 4 check: every templates/*.j2 must be valid for Datus and match the live GSSM schema.

- one statement per file (Datus splits on ';'), valid Jinja, parameters listed
- renders with sample values and parses as T-SQL (sqlglot)
- every table exists (or is a known view/function/CTE) and every alias.column exists on its table

usage: check_templates.py SEMANTIC_RAW_DB [TEMPLATE_DIR]
"""
import glob
import os
import sqlite3
import sys

import jinja2
import jinja2.meta
import sqlglot
from sqlglot import exp
from sqlglot.optimizer.scope import traverse_scope

# objects that exist on the server but are not tables (columns as inferred in knowledge/gssm-views-and-functions.md)
NON_TABLES = {
    'geographicalareaview': {'regionid', 'region', 'zoneid', 'zone', 'areaid', 'area', 'territoryid', 'territory'},
    'fn_outlets': {'outletid', 'outlettitle', 'issuprressed', 'status', 'channeltypeid'},
}


def check(path, cols):
    text = open(path).read()
    problems = []
    body = text.strip()
    if body.rstrip(';').count(';'):
        problems.append('more than one statement (Datus splits on ;) - check comments too')
    env = jinja2.Environment()
    params = sorted(jinja2.meta.find_undeclared_variables(env.parse(text)))
    sample = {p: ('2026-11-01' if 'date' in p or 'month' in p else 0) for p in params}
    sql = env.from_string(text).render(**sample)
    try:
        tree = sqlglot.parse_one(sql, read='tsql')
    except sqlglot.errors.ParseError as e:
        return params, [f'T-SQL parse error: {str(e)[:200]}']
    for scope in traverse_scope(tree):  # aliases are resolved per SELECT, as SQL Server does
        for al, src in scope.sources.items():
            if not isinstance(src, exp.Table):
                continue  # derived table or CTE
            name = table_name(src)
            if name not in cols and name not in NON_TABLES and name not in {c.alias_or_name.lower() for c in tree.find_all(exp.CTE)}:
                problems.append(f'unknown table {name}')
        for col in scope.columns:
            src = scope.sources.get(col.table)
            if not isinstance(src, exp.Table):
                continue
            name = table_name(src)
            known = cols.get(name) or NON_TABLES.get(name)
            if known is not None and col.name.lower() not in known:
                problems.append(f'unknown column {col.table}.{col.name} (table {name})')
    return params, sorted(set(problems))


def table_name(t):
    # table-valued functions such as dbo.fn_Outlets(@businessId) parse with an empty name
    return (t.name or (t.this.name if isinstance(t.this, exp.Func) else t.this.sql())).lower()


def main(db, tdir='templates'):
    c = sqlite3.connect(db)
    cols = {}
    for t, col in c.execute("select table_name, column_name from raw_columns where source_system='gssm'"):
        cols.setdefault(t.lower(), set()).add(col.lower())
    bad = 0
    for path in sorted(glob.glob(os.path.join(tdir, '*.j2'))):
        params, problems = check(path, cols)
        bad += bool(problems)
        print(f"{'FAIL' if problems else 'ok  '} {os.path.basename(path)}  params: {', '.join(params)}")
        for p in problems:
            print('      -', p)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main(*sys.argv[1:3])
