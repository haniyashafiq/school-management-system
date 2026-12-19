from datetime import datetime, timezone
from functools import wraps

from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from .models import AdminUser, db

auth_bp = Blueprint("auth", __name__, template_folder="templates")


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("admin_id"):
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)

    return wrapped


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("admin_id"):
            return redirect(url_for("auth.login", next=request.path))
        if session.get("role_name") != "ADMIN":
            flash("This action needs the administrator role.", "warning")
            return redirect(url_for("dashboard.dashboard"))
        return view(*args, **kwargs)

    return wrapped


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = AdminUser.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            session.clear()
            session.permanent = True
            session["admin_id"] = user.admin_id
            session["username"] = user.username
            session["full_name"] = user.full_name
            session["role_name"] = user.role_name
            user.last_login = datetime.now(timezone.utc)
            db.session.commit()
            return redirect(request.args.get("next") or url_for("dashboard.dashboard"))
        flash("Incorrect username or password.", "danger")
    return render_template("login.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("You have been signed out.", "info")
    return redirect(url_for("auth.login"))
