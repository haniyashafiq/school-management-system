"""Two sessions race to pay the remaining balance of one fee.

Session A and Session B both SELECT the fee FOR UPDATE through sp_record_payment.
One commit succeeds; the other must roll back because of the overpayment trigger.
"""
from __future__ import annotations

import os
from pathlib import Path

import psycopg2
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
EVIDENCE = ROOT / "evidence"
EVIDENCE.mkdir(exist_ok=True)


def connect():
    return psycopg2.connect(
        host=os.environ.get("PGHOST", "localhost"),
        port=os.environ.get("PGPORT", "5432"),
        user=os.environ.get("PGUSER", "postgres"),
        password=os.environ["PGPASSWORD"],
        dbname="school_hq",
    )


def main() -> None:
    lines = []
    setup = connect()
    setup.autocommit = True
    cur = setup.cursor()
    cur.execute(
        """
        INSERT INTO fee (student_id, year_id, fee_title, amount_due, due_date, status)
        VALUES (1, 2, 'Concurrency Lab Fee', 1000.00, CURRENT_DATE, 'Unpaid')
        RETURNING fee_id
        """
    )
    fee_id = cur.fetchone()[0]
    lines.append(f"Created fee_id={fee_id} with amount_due=1000.00 and no payments.")

    a = connect()
    b = connect()
    a.autocommit = False
    b.autocommit = False
    ca, cb = a.cursor(), b.cursor()

    ca.execute("CALL sp_record_payment(%s, %s, %s)", (fee_id, 1000, "Cash"))
    lines.append("Session A: CALL sp_record_payment(..., 1000) — waiting to commit.")

    cb.execute("SET lock_timeout = '2s'")
    try:
        cb.execute("CALL sp_record_payment(%s, %s, %s)", (fee_id, 1000, "Bank"))
        lines.append("Session B: unexpectedly acquired the lock before A committed.")
        b_ok = True
    except Exception as exc:
        b.rollback()
        b_ok = False
        lines.append(f"Session B blocked or failed while A held FOR UPDATE: {exc}")

    a.commit()
    lines.append("Session A: COMMIT — payment of 1000 is durable.")

    if not b_ok:
        try:
            cb.execute("CALL sp_record_payment(%s, %s, %s)", (fee_id, 1000, "Bank"))
            b.commit()
            lines.append("Session B: COMMIT succeeded after A; this should not happen.")
        except Exception as exc:
            b.rollback()
            lines.append(f"Session B after A committed: payment rejected ({type(exc).__name__}: {exc})")

    cur.execute(
        "SELECT status, amount_due, fn_outstanding_balance(fee_id) FROM fee WHERE fee_id = %s",
        (fee_id,),
    )
    status, due, bal = cur.fetchone()
    lines.append(f"Final fee status={status}, amount_due={due}, balance={bal}")
    cur.execute("SELECT COUNT(*) FROM payment WHERE fee_id = %s", (fee_id,))
    lines.append(f"Payment rows for this fee: {cur.fetchone()[0]}")

    text = "\n".join(lines) + "\n"
    (EVIDENCE / "concurrency_payment.txt").write_text(text, encoding="utf-8")
    print(text)

    ca.close(); cb.close(); a.close(); b.close()
    cur.close(); setup.close()


if __name__ == "__main__":
    main()
