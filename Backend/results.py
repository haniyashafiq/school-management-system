from flask import Blueprint, flash, redirect, render_template, request, url_for

from .auth import admin_required, login_required
from .pg import ProcedureError, call_procedure, rows
from .models import Course, Evaluation, EvaluationType, Student

results_bp = Blueprint("results", __name__, url_prefix="/results")


@results_bp.route("/", methods=["GET"])
@login_required
def view_results():
    result_rows = rows(
        """
        SELECT * FROM vw_student_result_summary
        ORDER BY student_name, eval_date
        LIMIT 400
        """
    )
    return render_template(
        "results.html",
        results=result_rows,
        students=Student.query.filter_by(is_archived=False).order_by(Student.last_name).limit(300).all(),
        evaluations=Evaluation.query.order_by(Evaluation.eval_date.desc()).all(),
        courses=Course.query.order_by(Course.course_name).all(),
        evaluation_types=EvaluationType.query.all(),
    )


@results_bp.route("/add", methods=["POST"])
@admin_required
def add_result():
    try:
        call_procedure(
            "sp_enter_marks",
            p_evaluation_id=int(request.form["evaluation_id"]),
            p_student_id=int(request.form["student_id"]),
            p_obtained_marks=request.form["obtained_marks"],
        )
        flash("Marks saved through sp_enter_marks.", "success")
    except ProcedureError as exc:
        flash(str(exc), "danger")
    return redirect(url_for("results.view_results"))


@results_bp.route("/edit/<int:result_id>", methods=["POST"])
@admin_required
def edit_result(result_id):
    from .models import Result, db

    result = Result.query.get_or_404(result_id)
    try:
        call_procedure(
            "sp_enter_marks",
            p_evaluation_id=result.evaluation_id,
            p_student_id=result.student_id,
            p_obtained_marks=request.form["obtained_marks"],
        )
        flash("Marks updated.", "success")
    except ProcedureError as exc:
        flash(str(exc), "danger")
    return redirect(url_for("results.view_results"))
