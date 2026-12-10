"""Generate the human review pages (docs/) from the pass outputs.

The YAML and CSV are for Datus; these pages say the same things in a form a
business analyst can check. Rerun after every pass, then `mkdocs build`.

usage: build_review_site.py   (run from the repo root)
"""
import csv
import os
import shutil

import yaml

INTRO = """# How to review

Each page shows what the semantic layer currently claims about GSSM, and the evidence
behind it. Your job is to say whether it is true **for Gourmet as it really works**.

1. Read a page. Use the **Review this page** button (top right) for anything wrong,
   missing or unclear. It opens a short form on GitHub; you need to be signed in.
2. Pick a verdict: *Correct*, *Needs a fix*, *Delete it* or *Not sure*.
3. If something is wrong, write what is correct and where that comes from
   (report name, Excel file, month). A number with its source is the most useful review.

One form per item is best. You do not need to review everything: focus on the areas you know.

| Pass | What it is | Built from |
|---|---|---|
| 1 – Joins | how tables connect | the 363 GSSM report-server procedures |
| 2 – Tables | which tables the agent uses | tables those reports read, live schema |
| 3 – Rules | business scope, geography, views, report list | the same procedures |
"""


def joins_page():
    rows = [r for r in csv.DictReader(open('evidence/gssm_joins.csv')) if int(r['procedures']) >= 3]
    out = ['# Pass 1 – How tables connect', '',
           f'{len(rows)} connections used by 3 or more production reports. Each row reads: '
           '*a row in the first table belongs to a row in the second table*, matched on these columns.', '',
           'Check: does the connection make business sense? Is a well-known connection missing?', '',
           '| # | From | To | Matched on | Reports | Example reports |', '|---|---|---|---|---|---|']
    for i, r in enumerate(rows, 1):
        on = r['from_column'] if r['from_column'].lower() == r['to_column'].lower() else f"{r['from_column']} = {r['to_column']}"
        out.append(f"| {i} | {r['from_table']} | {r['to_table']} | {on} | {r['procedures']} | {r['example_procedures'].replace(';', ', ')} |")
    return '\n'.join(out)


def tables_page():
    m = yaml.safe_load(open('subject/semantic_models/gssm_sql_server_replica/gssm_core.yml'))['semantic_model'][0]
    out = ['# Pass 2 – Tables the agent uses', '',
           f'{len(m["datasets"])} GSSM tables, chosen because 3 or more reports read them. '
           'Numbers columns (quantities, amounts, prices) are marked so the agent can add them up; '
           'dates are marked as time.', '',
           'Check: is an important table missing? Is a table here obsolete or only for testing?', '',
           '| # | Table | Reports reading it | Columns | Number columns | Date columns | Business scope |',
           '|---|---|---|---|---|---|---|']
    for i, d in enumerate(m['datasets'], 1):
        nums = [f['name'] for f in d['fields'] if 'dimension' not in f]
        dates = [f['name'] for f in d['fields'] if (f.get('dimension') or {}).get('is_time')]
        reports = d['description'].split(' GSSM reports')[0].replace('Read by ', '')
        scope = 'own businessId' if any(f['name'].lower() == 'businessid' for f in d['fields']) else (
            'via ' + d['description'].split('join ')[1].split(' ')[0] if 'join ' in d['description'] else '–')
        out.append(f"| {i} | {d['name']} | {reports} | {len(d['fields'])} | {', '.join(nums[:6])} | {', '.join(dates[:4])} | {scope} |")
    return '\n'.join(out)


def main():
    shutil.rmtree('docs', ignore_errors=True)
    os.makedirs('docs/knowledge')
    open('docs/index.md', 'w').write(INTRO)
    open('docs/pass-1-joins.md', 'w').write(joins_page())
    open('docs/pass-2-tables.md', 'w').write(tables_page())
    shutil.copy('AGENTS.md', 'docs/knowledge/AGENTS.md')
    for f in os.listdir('knowledge'):
        shutil.copy(os.path.join('knowledge', f), 'docs/knowledge/')
    print('docs/ written:', sorted(os.listdir('docs')), sorted(os.listdir('docs/knowledge')))


if __name__ == '__main__':
    main()
