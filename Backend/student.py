from flask import Blueprint, flash, redirect, render_template, request, url_for
from sqlalchemy import or_

from .auth import admin_required, login_required
from .pg import ProcedureError, call_procedure, rows, scalar
from .models import AcademicYear, Campus, Class, Student, db

student_bp = Blueprint("student", __name__, template_folder="templates")


def _lookups():
    return {
        "classes": Class.query.order_by(Class.class_name, Class.section).all(),
        "campuses": Campus.query.order_by(Campus.campus_id).all(),
        "academic_years": AcademicYear.query.order_by(AcademicYear.year_name.desc()).all(),
    }


@student_bp.route("/students")
@login_required
def student_page():
    q = request.args.get("q", "").strip()
    class_id = request.args.get("class_id", "").strip()
    campus_id = request.args.get("campus_id", "").strip()

    query = Student.query.filter_by(is_archived=False)
    if q:
        like = f"%{q}%"
        query = query.filter(
            or_(
                Student.first_name.ilike(like),
                Student.last_name.ilike(like),
                Student.email.ilike(like),
                Student.guardian_name.ilike(like),
            )
        )
    if class_id.isdigit():
        query = query.filter(Student.class_id == int(class_id))
    if campus_id:
        query = query.filter(Student.campus_id == campus_id)

    students = query.order_by(Student.last_name, Student.first_name).limit(200).all()
    return render_template("student.html", allStd=students, q=q, class_id=class_id, campus_id=campus_id, **_lookups())


@student_bp.route("/add_student", methods=["POST"])
@admin_required
def add_student_route():
    data = request.form
    try:
        call_procedure(
            "sp_add_student",
            p_first_name=data["first_name"],
            p_last_name=data["last_name"],
            p_gender=data["gender"],
            p_date_of_birth=data["date_of_birth"],
            p_guardian_name=data["guardian_name"],
            p_contact_no=data["contact_no"],
            p_email=data.get("email") or "",
            p_address=data["address"],
            p_admission_date=data["admission_date"],
            p_class_id=int(data["class_id"]),
        )
        flash("Student added through sp_add_student.", "success")
    except ProcedureError as exc:
        flash(str(exc), "danger")
    return redirect(url_for("student.student_page"))


@student_bp.route("/edit_student/<int:student_id>", methods=["GET", "POST"])
@admin_required
def edit_student(student_id):
    student = Student.query.get_or_404(student_id)
    if request.method == "POST":
        data = request.form
        student.first_name = data["first_name"]
        student.last_name = data["last_name"]
        student.gender = data["gender"]
        student.date_of_birth = data["date_of_birth"]
        student.guardian_name = data["guardian_name"]
        student.contact_no = data["contact_no"]
        student.email = data.get("email") or None
        student.address = data["address"]
        student.admission_date = data["admission_date"]
        student.class_id = int(data["class_id"])
        klass = Class.query.get(student.class_id)
        if klass:
            student.campus_id = klass.campus_id
        db.session.commit()
        flash("Student profile updated.", "success")
        return redirect(url_for("student.student_page"))
    return render_template("edit_student.html", student=student, **_lookups())


@student_bp.route("/archive_student/<int:student_id>", methods=["POST"])
@admin_required
def archive_student(student_id):
    student = Student.query.get_or_404(student_id)
    student.is_archived = True
    db.session.commit()
    flash("Student archived. Academic rows stay because ON DELETE RESTRICT.", "info")
    return redirect(url_for("student.student_page"))


@student_bp.route("/student/<int:student_id>")
@login_required
def student_profile(student_id):
    student = Student.query.get_or_404(student_id)
    attendance_pct = scalar("SELECT fn_attendance_percentage(:id)", id=student_id)
    attendance_rows = rows(
        """
        SELECT * FROM vw_student_attendance_summary
        WHERE student_id = :id
        """,
        id=student_id,
    )
    fee_rows = rows("SELECT * FROM vw_fee_status WHERE student_id = :id", id=student_id)
    result_rows = rows(
        "SELECT * FROM vw_student_result_summary WHERE student_id = :id ORDER BY eval_date",
        id=student_id,
    )
    return render_template(
        "student_profile.html",
        student=student,
        attendance_pct=attendance_pct,
        attendance_rows=attendance_rows,
        fee_rows=fee_rows,
        result_rows=result_rows,
    )
