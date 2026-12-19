"""Create databases, apply schema objects, and load seed data.

Usage (PowerShell, from the project root):
    $env:PGPASSWORD = '<postgres superuser password>'
    python database/setup_postgres.py
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import psycopg2
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

HOST = os.environ.get("PGHOST", "localhost")
PORT = os.environ.get("PGPORT", "5432")
USER = os.environ.get("PGUSER", "postgres")
PASSWORD = os.environ["PGPASSWORD"]
SQL_DIR = Path(__file__).resolve().parent


def connect(dbname: str, autocommit: bool = False):
    conn = psycopg2.connect(
        host=HOST, port=PORT, user=USER, password=PASSWORD, dbname=dbname
    )
    conn.autocommit = autocommit
    return conn


def run_file(conn, filename: str) -> None:
    path = SQL_DIR / filename
    sql = path.read_text(encoding="utf-8")
    with conn.cursor() as cur:
        cur.execute(sql)
    if not conn.autocommit:
        conn.commit()
    print(f"  applied {filename}")


def create_databases() -> None:
    conn = connect("postgres", autocommit=True)
    with conn.cursor() as cur:
        for db in ("school_hq", "school_khi", "school_lhr", "school_hq_restore_test"):
            cur.execute(f"DROP DATABASE IF EXISTS {db} WITH (FORCE)")
            print(f"  dropped {db} if it existed")
        cur.execute("CREATE DATABASE school_hq")
        cur.execute("CREATE DATABASE school_khi")
        cur.execute("CREATE DATABASE school_lhr")
        print("  created school_hq, school_khi, school_lhr")
    conn.close()


def main() -> int:
    print("Creating databases...")
    create_databases()

    print("Loading HQ schema...")
    conn = connect("school_hq")
    for name in (
        "01_schema.sql",
        "03_functions.sql",
        "04_procedures.sql",
        "05_triggers.sql",
        "06_views.sql",
        "02_seed.sql",
        "07_roles.sql",
    ):
        run_file(conn, name)
    conn.close()
    print("PostgreSQL HQ database is ready.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
