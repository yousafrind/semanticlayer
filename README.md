# Gourmet semantic layer (Datus knowledge base)

Datus knowledge-base files for Gourmet's GSSM (SQL Server) and ERPNext databases,
built pass by pass from real evidence: the live schema and the GSSM report-server
procedures. The layout matches a Datus / Data Wiz `kb/` folder, so each store can be
copied into a department's staging folder and approved as is.

```
AGENTS.md                          department guide, read first in every chat
knowledge/                         business facts (Markdown)
subject/semantic_models/<ds>/      datasets, relationships, metrics (YAML)
subject/sql_summaries/             reference SQL (question + SQL)
templates/                         parameterised SQL (Jinja2)
evidence/                          what each pass was built from (not loaded into Datus)
scripts/                           the pass scripts
raw/                               source dumps, NOT in git (see below)
```

## Rule for every store

Nothing goes in unless it is backed by evidence. Joins come from production report
procedures; metrics and reference SQL must reproduce a GSSM or ERP report's number
for a fixed test month before they are marked `verified`.

## Passes

| Pass | Store | Source | Status |
|---|---|---|---|
| 1 | `evidence/gssm_joins.csv` | joins in the 363 GSSM report procedures | done |
| 2 | `subject/semantic_models/gssm_sql_server_replica/gssm_core.yml` | tables the reports use, live columns, pass 1 joins | done |
| 3 | `knowledge/` + department `AGENTS.md` | business scope (`_BT` tables), geography, views, report catalogue | done |
| 4 | `templates/` | top report procedures | next |
| 5 | `subject/sql_summaries/` | top reports at a fixed month | |
| 6 | metrics | one per top report | |
| 7 | gauntlet | report outputs for the test month | |

## Running the passes

Put the source files in `raw/` (they contain encrypted passwords and personal data,
so they stay out of git):

- `raw/semantic_raw.db`: schema extract (tables, columns, ERPNext links, doctypes)
- `raw/procedure_sql/`: one `.txt` per GSSM report (`Report Name`, `Procedure`, body)

```
python3 scripts/mine_joins.py raw/procedure_sql raw/semantic_raw.db evidence/gssm_joins.csv
python3 scripts/build_gssm_model.py raw/procedure_sql raw/semantic_raw.db evidence/gssm_joins.csv \
        subject/semantic_models/gssm_sql_server_replica/gssm_core.yml
python3 scripts/build_catalogue.py raw/procedure_sql raw/semantic_raw.db knowledge/gssm-report-catalogue.md
```

`AGENTS.md` and the other `knowledge/` files are written by hand from the same evidence.

Requires Python 3 and PyYAML.

## Review site (for business analysts)

`docs/` holds plain-language review pages generated from each pass; every page has a
**Review this page** button that opens the review form (`.github/ISSUE_TEMPLATE/review.yml`)
in this private repo, labelled `review`. The site is hosted inside the company network,
not on GitHub Pages (Pages sites from a personal account are public).

On the host (e.g. the Ryzen):

```
git clone https://github.com/yousafrind/semanticlayer && cd semanticlayer && git checkout build
python3 -m venv .venv && .venv/bin/pip install -r requirements-docs.txt
.venv/bin/mkdocs build -d site
python3 -m http.server 8090 --bind 0.0.0.0 --directory site
```

Reviewers open `http://<host-ip>:8090` and need a GitHub account with access to this repo.
After each pass: `python3 scripts/build_review_site.py`, commit `docs/`, then on the host
`git pull && .venv/bin/mkdocs build -d site`.
