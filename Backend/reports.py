from flask import Blueprint, render_template

from .auth import login_required
from .pg import rows

reports_bp = Blueprint("reports", __name__, url_prefix="/reports")


@reports_bp.route("/")
@login_required
def reports_home():
    attendance = rows(
        """
        SELECT * FROM vw_student_attendance_summary
        ORDER BY attendance_pct, last_name
        LIMIT 200
        """
    )
    fees = rows(
        """
        SELECT * FROM vw_fee_status
        ORDER BY balance DESC, due_date
        LIMIT 200
        """
    )
    results = rows(
        """
        SELECT student_id, student_name, class_name, campus_id,
               ROUND(AVG(percentage), 2) AS avg_pct
        FROM vw_student_result_summary
        GROUP BY student_id, student_name, class_name, campus_id
        ORDER BY avg_pct DESC
        LIMIT 200
        """
    )
    campuses = rows(
        """
        SELECT campus_id, COUNT(*) AS student_count
        FROM dist_student
        GROUP BY campus_id
        ORDER BY campus_id
        """
        if _dist_exists()
        else "SELECT campus_id, COUNT(*) AS student_count FROM student GROUP BY campus_id"
    )
    return render_template(
        "reports.html",
        attendance=attendance,
        fees=fees,
        results=results,
        campuses=campuses,
    )


def _dist_exists():
    from sqlalchemy import text

    from .models import db

    found = db.session.execute(
        text("SELECT to_regclass('public.dist_student')")
    ).scalar()
    return found is not None
