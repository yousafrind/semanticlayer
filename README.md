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
studio/                            Semantic Studio, the shared editing workspace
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
| 4 | `templates/` + `knowledge/gssm-sales-definitions.md` | live logic of 5 core reports | done (not yet run on the replica) |
| 5 | `subject/sql_summaries/` | top reports at a fixed month | next |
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
python3 scripts/check_templates.py raw/semantic_raw.db      # Datus-valid, T-SQL parses, tables/columns exist
```

`AGENTS.md` and the other `knowledge/` files are written by hand from the same evidence.

Requires Python 3 and PyYAML.

## Semantic Studio (shared workspace)

`studio/` is a small web app for business people and analysts to build the layer together:
explore every table, join, rule, report and metric; edit with Markdown (Mermaid diagrams,
`[[page]]` links); comment, flag and give verdicts; brainstorm on a Kanban board; browse
tables and joins as a graph. Every save is a revision and can be restored. The admin ticks
items "Pick for Claude" and downloads them from **Export** as one Markdown bundle, which is
turned into Datus files here.

Run it on a Gourmet server (needs Docker; no internet needed after the image is built):

```
git clone https://github.com/yousafrind/semanticlayer && cd semanticlayer && git checkout build
docker compose up -d --build
docker compose exec studio python manage.py seed                       # adds new pass outputs; rerun after each pass
docker compose exec studio python manage.py adduser yousaf --admin     # asks for a password
```

Open `http://<server>:8090`. Add more people from **Users** (admins) or with `adduser`.
The data lives in one SQLite file in the `studio-data` volume: back it up.
Without Docker: `pip install -r studio/requirements.txt`, then from `studio/`:
`python manage.py seed`, `python manage.py adduser NAME --admin`,
`uvicorn app:app --host 0.0.0.0 --port 8090`. Check: `python studio/test_app.py`.
