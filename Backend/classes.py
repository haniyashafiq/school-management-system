from flask import Blueprint, flash, redirect, render_template, request, url_for

from .auth import admin_required, login_required
from .models import AcademicYear, Campus, Class, Course, db

classes_bp = Blueprint("classes", __name__, template_folder="templates")


@classes_bp.route("/classes")
@login_required
def show_class_course():
    classes = Class.query.order_by(Class.class_name, Class.section).all()
    courses = Course.query.order_by(Course.course_name).all()
    return render_template(
        "classes_courses.html",
        classes=classes,
        courses=courses,
        campuses=Campus.query.all(),
        years=AcademicYear.query.all(),
    )


@classes_bp.route("/classes/add", methods=["POST"])
@admin_required
def add_class():
    try:
        db.session.add(
            Class(
                class_name=request.form["class_name"],
                section=request.form["section"],
                year_id=int(request.form["year_id"]),
                campus_id=request.form["campus_id"],
            )
        )
        db.session.commit()
        flash("Class created.", "success")
    except Exception as exc:
        db.session.rollback()
        flash(str(exc), "danger")
    return redirect(url_for("classes.show_class_course"))


@classes_bp.route("/classes/delete/<int:class_id>", methods=["POST"])
@admin_required
def delete_class(class_id):
    klass = Class.query.get_or_404(class_id)
    try:
        db.session.delete(klass)
        db.session.commit()
        flash("Class deleted.", "success")
    except Exception as exc:
        db.session.rollback()
        flash(f"Delete blocked by foreign key: {exc}", "danger")
    return redirect(url_for("classes.show_class_course"))
