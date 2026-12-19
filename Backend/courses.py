from flask import Blueprint, flash, redirect, render_template, request, url_for

from .auth import admin_required, login_required
from .models import Class, Course, db

courses_bp = Blueprint("courses", __name__, template_folder="templates")


@courses_bp.route("/courses")
@login_required
def show_courses():
    return render_template(
        "courses.html",
        courses=Course.query.order_by(Course.course_code).all(),
        classes=Class.query.order_by(Class.class_name).all(),
    )


@courses_bp.route("/courses/add", methods=["POST"])
@admin_required
def add_course():
    try:
        db.session.add(
            Course(
                course_name=request.form["course_name"],
                course_code=request.form["course_code"],
                class_id=int(request.form["class_id"]),
            )
        )
        db.session.commit()
        flash("Course created.", "success")
    except Exception as exc:
        db.session.rollback()
        flash(str(exc), "danger")
    return redirect(url_for("courses.show_courses"))


@courses_bp.route("/courses/delete/<int:course_id>", methods=["POST"])
@admin_required
def delete_course(course_id):
    course = Course.query.get_or_404(course_id)
    try:
        db.session.delete(course)
        db.session.commit()
        flash("Course deleted.", "success")
    except Exception as exc:
        db.session.rollback()
        flash(f"Delete blocked by foreign key: {exc}", "danger")
    return redirect(url_for("courses.show_courses"))


@courses_bp.route("/courses/edit/<int:course_id>", methods=["GET", "POST"])
@admin_required
def edit_course_page(course_id):
    course = Course.query.get_or_404(course_id)
    if request.method == "POST":
        course.course_name = request.form["course_name"]
        course.course_code = request.form["course_code"]
        course.class_id = int(request.form["class_id"])
        db.session.commit()
        flash("Course updated.", "success")
        return redirect(url_for("courses.show_courses"))
    return render_template(
        "edit_course.html",
        course=course,
        classes=Class.query.order_by(Class.class_name).all(),
    )
