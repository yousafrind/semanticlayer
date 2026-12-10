"""Pass 3: GSSM report catalogue (knowledge/gssm-report-catalogue.md).

One line per report-server report: procedure, parameters, main tables, flags,
grouped by business area. Lets the agent go from a question to the report (and
procedure) that already answers it.

usage: build_catalogue.py PROCEDURE_DIR SEMANTIC_RAW_DB OUT_MD
"""
import os
import re
import sys
from collections import Counter, defaultdict

from mine_joins import COMMENT, REF, load_schema

# first match wins; ponytail: name keywords, good enough to group, not to define
AREAS = [
    ('Kreamy', r'kreamy'),
    ('Targets vs achievement', r'target|tarvs|achiev'),
    ('Primary sales and plant orders', r'primary|orderplanning|deliveryorder|keyaccount|returnable|ordertoplant'),
    ('Credit, collections and ledgers', r'credit|ledger|cash|dnrec|payment|ghalla'),
    ('Stock, dispatch and vehicles', r'stock|inventory|load|dispatch|departure|vehicle|forecast|supplychain|movement'),
    ('Deals, discounts and schemes', r'deal|discount|scheme|bundle|incentive|commission'),
    ('Orders and execution', r'order|execution|booking|preseller|invoice'),
    ('Secondary sales', r'sale(?!s?man)|buyer|national|sku'),
    ('Outlets, census and geography', r'outlet|cense|census|retailer|boundar|overlap|geo|suppress|agreement|channel|lpoc|gdukan'),
    ('Field force and attendance', r'callplan|attendance|itinerary|kpi|salesman|merchandiser|employee|induction|hr|driver|tracking|login|tab|usability|matomo|track'),
    ('Surveys, audits and complaints', r'survey|audit|question|complaint|feedback|assessment|market|infrastructure|asset'),
]
FLAG = re.compile(r'demo|test|old\b|_old|modify|before|\(\d\)', re.I)
MISSING_OBJECTS = ('fn_Outlets', 'GeographicalAreaView', 'OutletMapView', 'outletSaleInfo', 'vwProduct', 'ProductRates')


def area(name):
    return next((a for a, rx in AREAS if re.search(rx, name, re.I)), 'Other')


def parse(path, cols):
    text = open(path, errors='ignore').read()
    report = re.search(r'Report Name\s*:\s*(.+)', text, re.I).group(1).strip()
    proc = re.search(r'Procedure\s*:\s*(\S+)', text, re.I).group(1).strip()
    body = COMMENT.sub('', text)
    head = re.split(r'\bAS\s*\n\s*(?:BEGIN|SET|DECLARE|SELECT|IF|insert)', body, maxsplit=1, flags=re.I)[0]
    params = list(dict.fromkeys(p for p in re.findall(r'@(\w+)\s+(?:int|bigint|varchar|nvarchar|date|datetime|bit|decimal|float|char)', head, re.I)))
    tables = Counter(t.lower() for t, _ in REF.findall(body) if t.lower() in cols and not t.lower().endswith('_ct'))
    main = [next(iter(cols[t].values()))[0] for t, _ in tables.most_common(5)]
    notes = []
    if FLAG.search(report + ' ' + proc):
        notes.append('test/old version?')
    if re.search(r'sp_executesql|EXEC\s*\(', body, re.I):
        notes.append('dynamic SQL')
    used = [o for o in MISSING_OBJECTS if re.search(r'\b' + o + r'\b', body, re.I)]
    if used:
        notes.append('uses ' + ', '.join(used))
    return dict(report=report, proc=proc, params=params, main=main, notes=notes)


def main(proc_dir, db, out):
    cols = load_schema(db)
    rows = [parse(os.path.join(proc_dir, f), cols) for f in sorted(os.listdir(proc_dir))]
    groups = defaultdict(list)
    for r in rows:
        groups[area(r['report'] + ' ' + r['proc'])].append(r)
    lines = [
        '# GSSM report catalogue',
        '',
        f'All {len(rows)} reports on the GSSM report server, with the stored procedure behind each. '
        'When a question matches a report, the procedure is the trusted way that number is produced '
        'today: reuse its tables, joins and filters instead of inventing new ones.',
        '',
        '- Parameters are the procedure inputs. Most take `@businessId` (default 1) and a date range; '
        '`@geoType` picks the level: RE region, ZN zone, AR area, DN/DI distribution, RO route.',
        '- Do not EXEC these procedures to answer a question: most first insert a usage row into '
        '`ReportTrackingWithMenuId`, which fails on the read-only replica. Use the SELECT logic.',
        '- "test/old version?" means the name suggests a demo, test or superseded copy; prefer the plain version.',
        '- "uses fn_Outlets / GeographicalAreaView / ..." means the report depends on a view or function '
        'described in gssm-views-and-functions.md.',
        '',
    ]
    for name, _ in AREAS + [('Other', '')]:
        if not groups.get(name):
            continue
        lines += [f'## {name} ({len(groups[name])})', '', '| Report | Procedure | Parameters | Main tables | Notes |', '|---|---|---|---|---|']
        for r in sorted(groups[name], key=lambda r: r['report'].lower()):
            lines.append(f"| {r['report']} | `{r['proc']}` | {', '.join(r['params'])} | {', '.join(r['main'])} | {'; '.join(r['notes'])} |")
        lines.append('')
    open(out, 'w').write('\n'.join(lines))
    print(f'{len(rows)} reports in {len(groups)} areas -> {out}', {k: len(v) for k, v in groups.items()})


if __name__ == '__main__':
    assert area('Sale_Summary_Regions Sale_Summary_Regions') == 'Secondary sales'
    assert area('KreamyLoadSheet x') == 'Kreamy'
    assert area('kpissalesman_summary summary_kpissalesman_Route') == 'Field force and attendance'
    main(*sys.argv[1:4])
