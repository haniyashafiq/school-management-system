from flask import Blueprint, flash, redirect, render_template, request, url_for

from .auth import admin_required, login_required
from .models import Course, Evaluation, EvaluationType, db

evaluation_bp = Blueprint("evaluation", __name__, template_folder="templates")


@evaluation_bp.route("/evaluations")
@login_required
def evaluations():
    items = (
        Evaluation.query.join(EvaluationType)
        .join(Course)
        .add_columns(
            EvaluationType.type_name,
            Course.course_name,
            Course.course_code,
        )
        .order_by(Evaluation.eval_date.desc())
        .all()
    )
    return render_template(
        "evaluation.html",
        evaluations=items,
        courses=Course.query.order_by(Course.course_name).all(),
        types=EvaluationType.query.order_by(EvaluationType.type_name).all(),
    )


@evaluation_bp.route("/add_evaluation", methods=["POST"])
@admin_required
def add_evaluation():
    try:
        db.session.add(
            Evaluation(
                type_id=int(request.form["type_id"]),
                course_id=int(request.form["course_id"]),
                title=request.form["title"],
                total_marks=int(request.form["total_marks"]),
                eval_date=request.form["eval_date"],
            )
        )
        db.session.commit()
        flash("Evaluation created.", "success")
    except Exception as exc:
        db.session.rollback()
        flash(str(exc), "danger")
    return redirect(url_for("evaluation.evaluations"))


@evaluation_bp.route("/edit_evaluation/<int:evaluation_id>", methods=["GET", "POST"])
@admin_required
def edit_evaluation(evaluation_id):
    evaluation = Evaluation.query.get_or_404(evaluation_id)
    if request.method == "POST":
        evaluation.type_id = int(request.form["type_id"])
        evaluation.course_id = int(request.form["course_id"])
        evaluation.title = request.form["title"]
        evaluation.total_marks = int(request.form["total_marks"])
        evaluation.eval_date = request.form["eval_date"]
        db.session.commit()
        flash("Evaluation updated.", "success")
        return redirect(url_for("evaluation.evaluations"))
    return render_template(
        "edit_evaluation.html",
        evaluation=evaluation,
        types=EvaluationType.query.all(),
        courses=Course.query.all(),
    )


@evaluation_bp.route("/delete_evaluation/<int:evaluation_id>", methods=["POST"])
@admin_required
def delete_evaluation(evaluation_id):
    evaluation = Evaluation.query.get_or_404(evaluation_id)
    try:
        db.session.delete(evaluation)
        db.session.commit()
        flash("Evaluation deleted.", "success")
    except Exception as exc:
        db.session.rollback()
        flash(f"Delete blocked by foreign key: {exc}", "danger")
    return redirect(url_for("evaluation.evaluations"))
