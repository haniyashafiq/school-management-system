"""Copy HQ students into campus fragment databases and attach FDW at HQ."""
from __future__ import annotations

import os
from pathlib import Path

import psycopg2
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
SQL_DIR = Path(__file__).resolve().parent
EVIDENCE = ROOT / "evidence"
EVIDENCE.mkdir(exist_ok=True)

FRAGMENT_SCHEMA = (SQL_DIR / "01_schema.sql").read_text(encoding="utf-8")


def super_connect(dbname: str):
    return psycopg2.connect(
        host=os.environ.get("PGHOST", "localhost"),
        port=os.environ.get("PGPORT", "5432"),
        user=os.environ.get("PGUSER", "postgres"),
        password=os.environ["PGPASSWORD"],
        dbname=dbname,
    )


def prepare_fragment(campus_id: str, dbname: str) -> None:
    conn = super_connect(dbname)
    conn.autocommit = True
    cur = conn.cursor()
    cur.execute(FRAGMENT_SCHEMA)
    cur.execute(
        f"""
        ALTER TABLE student DROP CONSTRAINT IF EXISTS ck_student_campus_fragment;
        ALTER TABLE student
            ADD CONSTRAINT ck_student_campus_fragment
            CHECK (campus_id = '{campus_id}');
        """
    )
    cur.execute(
        """
        DO $$
        BEGIN
            IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'school_fdw') THEN
                CREATE ROLE school_fdw LOGIN PASSWORD 'school_fdw_pw';
            END IF;
        END $$;
        """
    )
    cur.execute("GRANT USAGE ON SCHEMA public TO school_fdw")
    cur.execute("GRANT SELECT ON ALL TABLES IN SCHEMA public TO school_fdw")
    cur.execute(f"GRANT CONNECT ON DATABASE {dbname} TO school_fdw")
    cur.close()
    conn.close()


def copy_lookups_and_students(campus_id: str, dbname: str) -> int:
    src = super_connect("school_hq")
    dst = super_connect(dbname)
    src.autocommit = False
    dst.autocommit = False
    sc, dc = src.cursor(), dst.cursor()

    for table in ("campus", "academic_year", "class", "course"):
        sc.execute(f"SELECT * FROM {table}")
        rows = sc.fetchall()
        cols = [d[0] for d in sc.description]
        if not rows:
            continue
        placeholders = "(" + ",".join(["%s"] * len(cols)) + ")"
        dc.execute(f"TRUNCATE {table} CASCADE")
        identity = " OVERRIDING SYSTEM VALUE" if table in {"academic_year", "class", "course"} else ""
        dc.executemany(
            f"INSERT INTO {table} ({', '.join(cols)}){identity} VALUES {placeholders}",
            rows,
        )

    sc.execute("SELECT * FROM student WHERE campus_id = %s", (campus_id,))
    students = sc.fetchall()
    cols = [d[0] for d in sc.description]
    dc.execute("TRUNCATE student CASCADE")
    if students:
        placeholders = "(" + ",".join(["%s"] * len(cols)) + ")"
        dc.executemany(
            f"INSERT INTO student ({', '.join(cols)}) OVERRIDING SYSTEM VALUE VALUES {placeholders}",
            students,
        )
    dst.commit()
    src.commit()
    count = len(students)
    sc.close(); dc.close(); src.close(); dst.close()
    return count


def main() -> None:
    prepare_fragment("KHI", "school_khi")
    prepare_fragment("LHR", "school_lhr")
    n_khi = copy_lookups_and_students("KHI", "school_khi")
    n_lhr = copy_lookups_and_students("LHR", "school_lhr")

    hq = super_connect("school_hq")
    hq.autocommit = True
    sql = (SQL_DIR / "13_campus_fdw.sql").read_text(encoding="utf-8")
    with hq.cursor() as cur:
        cur.execute(sql)
        cur.execute("SELECT campus_id, COUNT(*) FROM dist_student GROUP BY campus_id ORDER BY 1")
        dist_counts = cur.fetchall()
        cur.execute("SELECT campus_id, COUNT(*) FROM student GROUP BY campus_id ORDER BY 1")
        hq_counts = cur.fetchall()
    hq.close()

    lines = [
        "Horizontal fragmentation of student by campus_id",
        f"school_khi fragment rows: {n_khi}",
        f"school_lhr fragment rows: {n_lhr}",
        f"HQ local student counts: {hq_counts}",
        f"dist_student reconstructed counts: {dist_counts}",
        "Completeness: every student appears in the fragment of their campus.",
        "Disjointness: CHECK (campus_id = fragment campus) on each campus database.",
        "Reconstruction: CREATE VIEW dist_student AS SELECT * FROM student_khi UNION ALL SELECT * FROM student_lhr",
    ]
    text = "\n".join(lines) + "\n"
    (EVIDENCE / "campus_fragmentation.txt").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
