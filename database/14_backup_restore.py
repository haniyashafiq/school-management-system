"""Demonstrate backup and restore with pg_dump / pg_restore."""
from __future__ import annotations

import os
import subprocess
from pathlib import Path

import psycopg2
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
BACKUP_DIR = ROOT / "backups"
BACKUP_DIR.mkdir(exist_ok=True)
DUMP = BACKUP_DIR / "school_hq.dump"
EVIDENCE = ROOT / "evidence"
EVIDENCE.mkdir(exist_ok=True)

ENV = {
    **os.environ,
    "PGPASSWORD": os.environ["PGPASSWORD"],
    "PGUSER": os.environ.get("PGUSER", "postgres"),
    "PGHOST": os.environ.get("PGHOST", "localhost"),
    "PGPORT": os.environ.get("PGPORT", "5432"),
}


def psql_super(dbname: str, sql: str) -> None:
    subprocess.check_call(
        ["psql", "-d", dbname, "-c", sql, "-q"],
        env=ENV,
    )


def main() -> None:
    subprocess.check_call(
        ["pg_dump", "-Fc", "-d", "school_hq", "-f", str(DUMP)],
        env=ENV,
    )
    size = DUMP.stat().st_size
    psql_super("postgres", "DROP DATABASE IF EXISTS school_hq_restore_test WITH (FORCE)")
    psql_super("postgres", "CREATE DATABASE school_hq_restore_test")
    subprocess.check_call(
        ["pg_restore", "--no-owner", "-d", "school_hq_restore_test", str(DUMP)],
        env=ENV,
    )

    src = psycopg2.connect(dbname="school_hq", user=ENV["PGUSER"], password=ENV["PGPASSWORD"],
                           host=ENV["PGHOST"], port=ENV["PGPORT"])
    dst = psycopg2.connect(dbname="school_hq_restore_test", user=ENV["PGUSER"], password=ENV["PGPASSWORD"],
                           host=ENV["PGHOST"], port=ENV["PGPORT"])
    counts = {}
    for label, conn in (("original", src), ("restored", dst)):
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM student")
            students = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM payment")
            payments = cur.fetchone()[0]
            counts[label] = (students, payments)
        conn.close()

    lines = [
        f"pg_dump custom format written to {DUMP} ({size} bytes)",
        f"original  student={counts['original'][0]} payment={counts['original'][1]}",
        f"restored  student={counts['restored'][0]} payment={counts['restored'][1]}",
        "Recovery design (Lab 06): PostgreSQL uses WAL with steal/no-force buffering.",
        "A committed transaction is durable because its WAL records reached stable storage",
        "before COMMIT returned. pg_dump is the administrative backup used here to restore",
        "a copy of school_hq after a simulated loss of the restore-test database.",
    ]
    text = "\n".join(lines) + "\n"
    (EVIDENCE / "backup_restore.txt").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
