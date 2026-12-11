"""Pass 5: reference SQL (question + SQL pairs) rendered from the pass 4 templates.

Each pair fixes the template's parameters to one business and the test month, so it can be
run on the replica and compared with the report-server report for the same parameters.
All pairs are tagged `unverified` until that comparison is recorded as a match.

usage: build_reference_sql.py [OUT_DIR]   (run from the repo root)
"""
import hashlib
import os
import re
import sys

import jinja2
import yaml

DS = 'gssm_sql_server_replica'
NOV = {'from_date': '2026-11-01', 'to_date': '2026-11-30', 'month_start': '2026-11-01'}
ALL_GEO = {'region_id': 0, 'zone_id': 0, 'area_id': 0, 'distribution_id': 0, 'route_id': 0, 'geo_super_id': 0}

# question, template, parameters, subject path, report to compare with (and its parameters)
PAIRS = [
    ('What were secondary and primary sale quantities by region in November 2026 for GSSM (business 1)?',
     'gssm_sale_summary_by_region', {**ALL_GEO, **NOV, 'business_id': 1}, 'GSSM/Sales/By region',
     'Sale_Summary_Regions, 1-30 Nov 2026, business 1, all regions'),
    ('Which region sold the most units to outlets in November 2026 (GSSM)?',
     'gssm_sale_summary_by_region', {**ALL_GEO, **NOV, 'business_id': 1}, 'GSSM/Sales/By region',
     'Sale_Summary_Regions, 1-30 Nov 2026, business 1: highest SQty'),
    ('What were Kreamy (business 2) secondary and primary sale quantities by region in November 2026?',
     'gssm_sale_summary_by_region', {**ALL_GEO, **NOV, 'business_id': 2}, 'GSSM/Sales/By region',
     'Sale_Summary_Regions, 1-30 Nov 2026, business 2'),
    ('How much was ordered, delivered and still pending by route, pre-seller and product in November 2026 (GSSM)?',
     'gssm_order_vs_sale', {**ALL_GEO, **NOV, 'business_id': 1}, 'GSSM/Orders/Order vs sale',
     'sp_orderVsSaleReport, 1-30 Nov 2026, business 1, all geography'),
    ('How much of what pre-sellers booked in November 2026 was not delivered (GSSM)?',
     'gssm_order_vs_sale', {**ALL_GEO, **NOV, 'business_id': 1}, 'GSSM/Orders/Order vs sale',
     'sp_orderVsSaleReport, 1-30 Nov 2026, business 1: PendingQTY total'),
    ('What stock did distributions in region 4 hold by product type on 30 November 2026 (GSSM)?',
     'gssm_distribution_stock', {**ALL_GEO, 'region_id': 4, 'as_of_date': '2026-11-30', 'business_id': 1}, 'GSSM/Stock/Distribution stock',
     'Stock_Distribution, region 4, as of 30 Nov 2026, business 1 (rename the region once Q8 gives its name)'),
    ('How is primary sale tracking against the primary target this month, nationally, by variant and flavour?',
     'gssm_primary_vs_target', {**ALL_GEO}, 'GSSM/Targets/Primary vs target',
     'PrimaryVsTargetAchievment, current month, all regions (compare full-month target and month-to-date sale)'),
    ('What was secondary sale vs secondary target in November 2026 by variant and flavour (GSSM, all regions, GSSM part only)?',
     'gssm_secondary_vs_target', {**ALL_GEO, **NOV, 'business_id': 1}, 'GSSM/Targets/Secondary vs target',
     'SecondaryVsTargetAchievment for Nov 2026, business 1 (report adds ERP non-distribution customers: compare the GSSM part)'),
    ('What was Kreamy secondary sale vs target in November 2026 by variant and flavour?',
     'gssm_secondary_vs_target', {**ALL_GEO, **NOV, 'business_id': 2}, 'GSSM/Targets/Secondary vs target',
     'SecondaryVsTargetAchievment for Nov 2026, business 2'),
]


def slug(text):
    return re.sub(r'[^a-z0-9]+', '_', text.lower()).strip('_')[:60]


def main(out='subject/sql_summaries'):
    os.makedirs(out, exist_ok=True)
    env = jinja2.Environment(undefined=jinja2.StrictUndefined)
    written = []
    for question, tpl, params, subject, compare in PAIRS:
        text = open(f'templates/{tpl}.j2').read()
        notes = [ln[2:].strip() for ln in text.splitlines() if ln.startswith('--')]
        sql = '\n'.join(ln for ln in env.from_string(text).render(**params).splitlines() if not ln.startswith('--')).strip()
        used = {k: v for k, v in params.items() if re.search(r'{{\s*' + k + r'\s*}}', text)}
        name = f'{DS}__ref_{slug(question)}'
        doc = {
            'id': hashlib.md5((question + sql).encode()).hexdigest(),
            'name': question,
            'sql': sql,
            'summary': ' '.join(notes) + f" Parameters: {', '.join(f'{k}={v}' for k, v in used.items())}. "
                       f'Built from template {tpl}. UNVERIFIED until it matches report {compare}.',
            'search_text': question + ' ' + ' '.join(notes[:2]),
            'filepath': f'{out}/{name}.yaml',
            'subject_tree': subject,
            'tags': f'unverified,from-template,{tpl}',
        }  # same 8 keys as Datus's own reference SQL files: no extras
        with open(doc['filepath'], 'w') as fh:
            yaml.safe_dump(doc, fh, sort_keys=False, allow_unicode=True, width=110)
        written.append(doc['filepath'])
    print(f'{len(written)} reference SQL pairs -> {out}')


if __name__ == '__main__':
    main(*sys.argv[1:2])
