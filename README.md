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
| 5 | `subject/sql_summaries/` | 9 question+SQL pairs rendered from the templates (Nov 2026; business 1 GSSM and 2 Kreamy) | drafted, unverified |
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
python3 scripts/build_reference_sql.py                      # pass 5: reference SQL from the templates
```

`scripts/gssm_discovery.sql` is a read-only script for the GSSM replica that answers the open questions in
`AGENTS.md` (businesses, view definitions, order status codes, stock table grain, NRP freshness, the two primary
sources, excluded products, region names). The studio seed turns each of its questions, and each reference SQL
pair, into an item waiting for the data engineer.

`AGENTS.md` and the other `knowledge/` files are written by hand from the same evidence.

Requires Python 3 and PyYAML.

## Semantic Studio (shared workspace)

`studio/` is the web app where business people, BAs and data engineers build the layer together.
Every definition moves through one pipeline, and each stage has an owner:

| Stage | Owner | What happens |
|---|---|---|
| Idea | anyone | a question, definition, flow or brainstorm is raised |
| Define | BA | business meaning written; the report or Excel with the true number named |
| Map | data engineer | tables and joins linked; SQL written or a template picked; run for a test month |
| Check | BA or department reviewer | report number vs SQL number recorded; match within tolerance (1% default) |
| Approved | lead | exported to Claude, who builds the Datus files |
| Published | – | in the Datus knowledge base (passes 1-3 are seeded here; templates start at Map) |

**Move** hands an item to the next stage (optionally to a named person, with a note; a note is required to send
back or reject) and notifies the new owner. **My work** shows what is waiting for you. `@name` in a comment or note
notifies that person. Approval is never blocked, but the studio warns when an item is approved without a matching
check, by someone who is not a BA, or by the person who ran the SQL. Roles: contributor, BA, data engineer,
department reviewer, lead (leads manage people under **Users**). The in-app **How it works** page explains this to users.

Also: Markdown pages with Mermaid diagrams (**+ Insert diagram** starters) and `[[page]]` links, full history with
restore, comments/flags/verdicts, a graph of tables and joins, activity feed, and **Export** of approved items
(with their checks, SQL and discussion) as one Markdown file for Claude.

**Notifications:** in-app always. Each person chooses in their profile: email instantly, a daily digest (one
email a day at `DIGEST_HOUR` listing what waits for them), or no email. Email needs an SMTP server: set
`SMTP_*` in `docker-compose.yml` (password in an `.env` file). Without it, emails are skipped.

Run it on a Gourmet server (needs Docker; no internet needed after the image is built):

```
git clone https://github.com/yousafrind/semanticlayer && cd semanticlayer && git checkout build
docker compose up -d --build
docker compose exec studio python manage.py seed                       # adds new pass outputs; rerun after each pass
docker compose exec studio python manage.py adduser yousaf --role lead --email you@company
```

Open `STUDIO_URL` (default port 8090) and add people under **Users** with their role and email.
The data lives in one SQLite file in the `studio-data` volume: back it up.
Without Docker: `pip install -r studio/requirements.txt`, then from `studio/`: `python manage.py seed`,
`python manage.py adduser NAME --role lead`, `uvicorn app:app --host 0.0.0.0 --port 8090`.
Check: `python studio/test_app.py` (runs the whole BA -> engineer -> BA -> lead flow, emails included).
