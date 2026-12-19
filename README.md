# School Management System (CSC-470 CCA)

Flask web application on **PostgreSQL 18** for Bahria University Advance Database Lab. MongoDB stores student notes. Campus fragments reconstruct at HQ through `postgres_fdw`.

Group: Saniya Ahmed (02-134232-053), Haniya Shafiq (02-134232-070).

The proposal named SQL Server. This repository uses PostgreSQL, which the CCA brief allows. Details: `docs/CHANGE_NOTE.md`, `docs/REPORT.md`.

## Prerequisites

- PostgreSQL 18 (`psql`, `pg_dump`, `pg_restore` on PATH)
- MongoDB listening on `localhost:27017`
- Python 3.11+

## Setup

```powershell
cd D:\projects\student-record-system
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
# Edit .env: PGPASSWORD, APP_DB_PASSWORD, FLASK_SECRET_KEY
python database/setup_postgres.py
python database/run_evidence.py
pytest -q
python -m Backend.run
```

Open `http://127.0.0.1:5000` and sign in as `admin` / `Admin@123`.

`run_evidence.py` loads ~2000 students, captures EXPLAIN before/after indexes, runs the payment concurrency demo, copies campus fragments, restores a backup copy, and seeds MongoDB.

## Project layout

| Path | Role |
| --- | --- |
| `database/01_schema.sql` … `07_roles.sql` | 3NF schema, functions, procedures, triggers, views, RBAC |
| `database/09_generate_data.py` | Large dataset for plans |
| `database/10_indexes.sql` | Secondary indexes |
| `database/13_campus_fdw.sql` | Horizontal fragments |
| `database/16_oracle_object_relational.sql` | Labs 01–02 LiveSQL appendix |
| `Backend/` | Flask application (calls `sp_*` and views) |
| `docs/` | ERD, data dictionary, report, viva sheet |
| `evidence/` | EXPLAIN, concurrency, backup, MongoDB, FDW logs |
| `tests/` | Proposal test cases |

## Oracle appendix

Paste `database/16_oracle_object_relational.sql` into [Oracle LiveSQL](https://livesql.oracle.com).
