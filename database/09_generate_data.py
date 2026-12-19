"""Load a larger dataset so indexing and EXPLAIN comparisons are meaningful."""
from __future__ import annotations

import os
import random
from datetime import date, timedelta
from pathlib import Path

import psycopg2
from dotenv import load_dotenv
from psycopg2.extras import execute_values

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

FIRST = [
    "Ahmed", "Bilal", "Daniyal", "Ehsan", "Fahad", "Hamza", "Ibrahim", "Junaid",
    "Kamran", "Laiba", "Maha", "Noor", "Omar", "Parisa", "Qasim", "Rida",
    "Sana", "Talha", "Usman", "Zara",
]
LAST = [
    "Ali", "Butt", "Chaudhry", "Dar", "Farooq", "Hussain", "Iqbal", "Javed",
    "Khan", "Malik", "Nawaz", "Qureshi", "Raza", "Sheikh", "Siddiqui", "Yousuf",
]
GUARDIANS = ["Imran", "Nadia", "Tariq", "Farah", "Saeed", "Hina", "Asif", "Rabia"]


def connect():
    return psycopg2.connect(
        host=os.environ.get("PGHOST", "localhost"),
        port=os.environ.get("PGPORT", "5432"),
        user=os.environ.get("PGUSER", "postgres"),
        password=os.environ["PGPASSWORD"],
        dbname="school_hq",
    )


def main() -> None:
    rng = random.Random(470)
    conn = connect()
    conn.autocommit = False
    cur = conn.cursor()

    cur.execute("SELECT class_id, campus_id FROM class")
    classes = cur.fetchall()
    cur.execute("SELECT year_id FROM academic_year ORDER BY year_id DESC LIMIT 1")
    year_id = cur.fetchone()[0]
    cur.execute("SELECT course_id, class_id FROM course")
    courses = cur.fetchall()
    cur.execute("SELECT evaluation_id, course_id, total_marks FROM evaluation")
    evaluations = cur.fetchall()

    students = []
    for i in range(1, 2001):
        first = rng.choice(FIRST)
        last = rng.choice(LAST)
        gender = "Male" if i % 2 == 0 else "Female"
        class_id, campus_id = classes[i % len(classes)]
        dob = date(2008, 1, 1) + timedelta(days=rng.randint(0, 2500))
        students.append((
            first, last, gender, dob,
            f"{rng.choice(GUARDIANS)} {last}",
            f"03{rng.randint(100000000, 199999999)}",
            f"gen{i:04d}@school.edu",
            f"House {i}, {campus_id}",
            date(2025, 8, 1) + timedelta(days=rng.randint(0, 20)),
            class_id, campus_id,
        ))

    execute_values(
        cur,
        """
        INSERT INTO student (
            first_name, last_name, gender, date_of_birth, guardian_name,
            contact_no, email, address, admission_date, class_id, campus_id
        ) VALUES %s
        """,
        students,
        page_size=500,
    )
    print(f"inserted {len(students)} generated students")

    cur.execute("SELECT student_id, class_id FROM student WHERE email LIKE 'gen%@school.edu'")
    gen_students = cur.fetchall()
    course_by_class = {}
    for course_id, class_id in courses:
        course_by_class.setdefault(class_id, []).append(course_id)

    attendance_rows = []
    fee_rows = []
    for student_id, class_id in gen_students:
        course_ids = course_by_class.get(class_id, [])
        for day in range(8):
            att_date = date(2025, 9, 1) + timedelta(days=day)
            status = rng.choice(["Present", "Present", "Present", "Late", "Absent", "Leave"])
            if course_ids:
                attendance_rows.append((student_id, course_ids[0], att_date, status))
        due = 10000 if class_id <= 2 else 12000
        fee_rows.append((
            student_id, year_id, "Term 1 Tuition", due,
            date(2025, 9, 10), "Unpaid",
        ))

    execute_values(
        cur,
        "INSERT INTO attendance (student_id, course_id, att_date, status) VALUES %s",
        attendance_rows,
        page_size=1000,
    )
    print(f"inserted {len(attendance_rows)} attendance rows")

    execute_values(
        cur,
        """
        INSERT INTO fee (student_id, year_id, fee_title, amount_due, due_date, status)
        VALUES %s
        """,
        fee_rows,
        page_size=500,
    )
    print(f"inserted {len(fee_rows)} fee rows")

    result_rows = []
    eval_by_course = {}
    for evaluation_id, course_id, total_marks in evaluations:
        eval_by_course.setdefault(course_id, []).append((evaluation_id, total_marks))
    for student_id, class_id in gen_students[:800]:
        for course_id in course_by_class.get(class_id, []):
            for evaluation_id, total_marks in eval_by_course.get(course_id, []):
                marks = rng.randint(int(total_marks * 0.4), total_marks)
                result_rows.append((evaluation_id, student_id, marks))
    if result_rows:
        execute_values(
            cur,
            "INSERT INTO result (evaluation_id, student_id, obtained_marks) VALUES %s",
            result_rows,
            page_size=1000,
        )
        print(f"inserted {len(result_rows)} result rows")

    conn.commit()
    cur.close()
    conn.close()
    print("large dataset loaded")


if __name__ == "__main__":
    main()
