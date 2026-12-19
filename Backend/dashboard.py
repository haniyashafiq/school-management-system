from datetime import date, timedelta

from flask import Blueprint, render_template
from sqlalchemy import func, text

from .auth import login_required
from .models import Attendance, Class, Course, Evaluation, Payment, Student, db

dashboard_bp = Blueprint("dashboard", __name__, template_folder="templates")


@dashboard_bp.route("/dashboard")
@login_required
def dashboard():
    today = date.today()
    last_month = today - timedelta(days=30)

    student_count = Student.query.filter_by(is_archived=False).count()
    male_count = Student.query.filter_by(gender="Male", is_archived=False).count()
    female_count = Student.query.filter_by(gender="Female", is_archived=False).count()
    recent_students = (
        Student.query.filter_by(is_archived=False)
        .order_by(Student.student_id.desc())
        .limit(5)
        .all()
    )

    present_count = Attendance.query.filter(
        Attendance.status == "Present",
        Attendance.att_date.between(last_month, today),
    ).count()
    absent_count = Attendance.query.filter(
        Attendance.status == "Absent",
        Attendance.att_date.between(last_month, today),
    ).count()

    total_fees_paid = db.session.query(func.coalesce(func.sum(Payment.amount_paid), 0)).scalar()
    outstanding = db.session.execute(
        text("SELECT COALESCE(SUM(balance), 0) FROM vw_fee_status")
    ).scalar()

    upcoming_evaluations = (
        Evaluation.query.filter(
            Evaluation.eval_date >= today,
            Evaluation.eval_date <= today + timedelta(days=60),
        )
        .order_by(Evaluation.eval_date)
        .limit(8)
        .all()
    )

    return render_template(
        "dashboard.html",
        student_count=student_count,
        male_count=male_count,
        female_count=female_count,
        recent_students=recent_students,
        present_count=present_count,
        absent_count=absent_count,
        total_fees_paid=total_fees_paid,
        outstanding=outstanding,
        upcoming_evaluations=upcoming_evaluations,
        class_count=Class.query.count(),
        course_count=Course.query.count(),
    )
