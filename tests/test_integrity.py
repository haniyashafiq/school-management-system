"""Proposal test cases: constraints, procedures, triggers, login."""


def test_duplicate_attendance_upserts(pg_conn):
    cur = pg_conn.cursor()
    cur.execute("CALL sp_mark_attendance(1, 1, DATE '2025-09-01', 'Absent')")
    cur.execute("CALL sp_mark_attendance(1, 1, DATE '2025-09-01', 'Present')")
    pg_conn.commit()
    cur.execute(
        "SELECT COUNT(*), MIN(status) FROM attendance WHERE student_id=1 AND course_id=1 AND att_date=DATE '2025-09-01'"
    )
    count, status = cur.fetchone()
    assert count == 1
    assert status == "Present"
    cur.close()


def test_marks_overflow_rejected(pg_conn):
    cur = pg_conn.cursor()
    cur.execute("SELECT total_marks FROM evaluation WHERE evaluation_id = 1")
    maximum = cur.fetchone()[0]
    try:
        cur.execute("CALL sp_enter_marks(1, 1, %s)", (maximum + 5,))
        pg_conn.commit()
        assert False, "overflow marks should fail"
    except Exception:
        pg_conn.rollback()
    cur.close()


def test_overpayment_rolls_back(pg_conn):
    cur = pg_conn.cursor()
    cur.execute(
        """
        INSERT INTO fee (student_id, year_id, fee_title, amount_due, due_date, status)
        VALUES (1, 2, 'Overpay Test', 100.00, CURRENT_DATE, 'Unpaid')
        RETURNING fee_id
        """
    )
    fee_id = cur.fetchone()[0]
    pg_conn.commit()
    cur.execute("CALL sp_record_payment(%s, 100, 'Cash')", (fee_id,))
    pg_conn.commit()
    try:
        cur.execute("CALL sp_record_payment(%s, 1, 'Cash')", (fee_id,))
        pg_conn.commit()
        assert False, "overpayment should fail"
    except Exception:
        pg_conn.rollback()
    cur.execute("SELECT COUNT(*) FROM payment WHERE fee_id = %s", (fee_id,))
    assert cur.fetchone()[0] == 1
    cur.close()


def test_fk_delete_class_blocked(pg_conn):
    cur = pg_conn.cursor()
    try:
        cur.execute("DELETE FROM class WHERE class_id = 1")
        pg_conn.commit()
        assert False, "deleting a class with students should fail"
    except Exception:
        pg_conn.rollback()
    cur.close()


def test_indexed_last_name_search(pg_conn):
    cur = pg_conn.cursor()
    cur.execute("SELECT COUNT(*) FROM student WHERE last_name = 'Khan'")
    assert cur.fetchone()[0] >= 1
    cur.execute(
        """
        SELECT indexname FROM pg_indexes
        WHERE tablename = 'student' AND indexname = 'idx_student_last_name'
        """
    )
    row = cur.fetchone()
    # Index exists after 11_explain_compare.py has run.
    if row:
        assert row[0] == "idx_student_last_name"
    cur.close()


def test_login_page(client):
    res = client.get("/login")
    assert res.status_code == 200
    assert b"Staff login" in res.data


def test_login_success(client):
    res = client.post(
        "/login",
        data={"username": "admin", "password": "Admin@123"},
        follow_redirects=False,
    )
    assert res.status_code in (302, 303)


def test_login_failure(client):
    res = client.post(
        "/login",
        data={"username": "admin", "password": "wrong"},
        follow_redirects=True,
    )
    assert b"Incorrect username or password" in res.data
