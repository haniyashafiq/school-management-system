from flask import Blueprint, flash, redirect, render_template, request, url_for

from .auth import admin_required, login_required
from .pg import ProcedureError, call_procedure, rows
from .models import AcademicYear, Fee, Student, db

fees_bp = Blueprint("fees", __name__, template_folder="templates")


@fees_bp.route("/fees", methods=["GET", "POST"])
@login_required
def fees_page():
    if request.method == "POST":
        try:
            fee = Fee(
                student_id=int(request.form["student_id"]),
                year_id=int(request.form["year_id"]),
                fee_title=request.form["fee_title"],
                amount_due=request.form["amount_due"],
                due_date=request.form["due_date"],
                status="Unpaid",
            )
            db.session.add(fee)
            db.session.commit()
            flash("Fee due created. Record payments separately.", "success")
        except Exception as exc:
            db.session.rollback()
            flash(str(exc), "danger")
        return redirect(url_for("fees.fees_page"))

    status = request.args.get("status", "").strip()
    student_q = request.args.get("student", "").strip()
    sql = "SELECT * FROM vw_fee_status WHERE 1=1"
    params = {}
    if status:
        sql += " AND status = :status"
        params["status"] = status
    if student_q:
        sql += " AND (CAST(student_id AS TEXT) = :student OR last_name ILIKE :like OR first_name ILIKE :like)"
        params["student"] = student_q
        params["like"] = f"%{student_q}%"
    sql += " ORDER BY due_date, last_name LIMIT 150"
    fee_rows = rows(sql, **params)

    return render_template(
        "fees.html",
        fees=fee_rows,
        students=Student.query.filter_by(is_archived=False).order_by(Student.last_name).limit(300).all(),
        years=AcademicYear.query.all(),
        status=status,
        student_q=student_q,
        pending_count=sum(1 for f in fee_rows if f["status"] != "Paid"),
    )


@fees_bp.route("/fees/pay/<int:fee_id>", methods=["POST"])
@admin_required
def record_payment(fee_id):
    try:
        call_procedure(
            "sp_record_payment",
            p_fee_id=fee_id,
            p_amount=request.form["amount"],
            p_method=request.form["method"],
        )
        flash("Payment recorded through sp_record_payment.", "success")
    except ProcedureError as exc:
        flash(str(exc), "danger")
    return redirect(url_for("fees.fees_page"))
