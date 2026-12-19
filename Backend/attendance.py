from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for

from .auth import admin_required, login_required
from .pg import ProcedureError, call_procedure
from .models import Class, Course, Student

attendance_bp = Blueprint("attendance", __name__, url_prefix="/attendance")


@attendance_bp.route("/")
@login_required
def attendance_page():
    classes = Class.query.order_by(Class.class_name, Class.section).all()
    courses = Course.query.order_by(Course.course_name).all()
    return render_template("attendance.html", classes=classes, courses=courses)


@attendance_bp.route("/students", methods=["POST"])
@login_required
def fetch_students():
    data = request.get_json(force=True)
    class_id = data.get("class_id")
    students = (
        Student.query.filter_by(class_id=class_id, is_archived=False)
        .order_by(Student.last_name)
        .all()
    )
    return jsonify(
        [
            {
                "student_id": s.student_id,
                "name": f"{s.first_name} {s.last_name}",
                "class_id": s.class_id,
            }
            for s in students
        ]
    )


@attendance_bp.route("/submit", methods=["POST"])
@admin_required
def submit_attendance():
    data = request.get_json(force=True)
    course_id = int(data["course_id"])
    att_date = data["date"]
    try:
        for record in data["attendance"]:
            call_procedure(
                "sp_mark_attendance",
                p_student_id=int(record["student_id"]),
                p_course_id=course_id,
                p_att_date=att_date,
                p_status=record["status"],
            )
        return jsonify({"message": "Attendance saved through sp_mark_attendance."})
    except ProcedureError as exc:
        return jsonify({"message": str(exc)}), 400


@attendance_bp.route("/mark", methods=["POST"])
@admin_required
def mark_form():
    try:
        call_procedure(
            "sp_mark_attendance",
            p_student_id=int(request.form["student_id"]),
            p_course_id=int(request.form["course_id"]),
            p_att_date=request.form["att_date"],
            p_status=request.form["status"],
        )
        flash("Attendance marked.", "success")
    except ProcedureError as exc:
        flash(str(exc), "danger")
    return redirect(url_for("attendance.attendance_page"))
