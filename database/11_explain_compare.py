"""Capture EXPLAIN (ANALYZE, BUFFERS) before and after secondary indexes."""
from __future__ import annotations

import os
from pathlib import Path

import psycopg2
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
EVIDENCE = ROOT / "evidence"
EVIDENCE.mkdir(exist_ok=True)

QUERY = """
SELECT s.student_id, s.first_name, s.last_name, c.class_name, a.att_date, a.status
FROM student s
JOIN class c ON c.class_id = s.class_id
JOIN attendance a ON a.student_id = s.student_id
WHERE s.last_name = 'Khan'
  AND a.att_date BETWEEN DATE '2025-09-01' AND DATE '2025-09-08'
ORDER BY s.student_id, a.att_date
"""


def connect():
    return psycopg2.connect(
        host=os.environ.get("PGHOST", "localhost"),
        port=os.environ.get("PGPORT", "5432"),
        user=os.environ.get("PGUSER", "postgres"),
        password=os.environ["PGPASSWORD"],
        dbname="school_hq",
    )


def explain(cur) -> str:
    cur.execute("EXPLAIN (ANALYZE, BUFFERS, FORMAT TEXT) " + QUERY)
    return "\n".join(row[0] for row in cur.fetchall())


def main() -> None:
    conn = connect()
    conn.autocommit = True
    cur = conn.cursor()

    before = explain(cur)
    (EVIDENCE / "explain_before_indexes.txt").write_text(before, encoding="utf-8")
    print("wrote evidence/explain_before_indexes.txt")

    index_sql = (Path(__file__).with_name("10_indexes.sql")).read_text(encoding="utf-8")
    cur.execute(index_sql)
    print("created secondary indexes")

    after = explain(cur)
    (EVIDENCE / "explain_after_indexes.txt").write_text(after, encoding="utf-8")
    print("wrote evidence/explain_after_indexes.txt")

    cur.close()
    conn.close()


if __name__ == "__main__":
    main()
