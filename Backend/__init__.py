from flask import Flask, flash, redirect, render_template, request, session, url_for
from pymongo import MongoClient

from .config import Config
from .models import db


def create_app(config_class=Config):
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object(config_class)
    app.permanent_session_lifetime = app.config["PERMANENT_SESSION_LIFETIME"]

    db.init_app(app)
    app.mongo = MongoClient(app.config["MONGO_URI"])
    app.mongo_db = app.mongo[app.config["MONGO_DB"]]

    from .attendance import attendance_bp
    from .auth import auth_bp
    from .classes import classes_bp
    from .courses import courses_bp
    from .dashboard import dashboard_bp
    from .evaluation import evaluation_bp
    from .fees import fees_bp
    from .notes import notes_bp
    from .reports import reports_bp
    from .results import results_bp
    from .student import student_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(attendance_bp)
    app.register_blueprint(classes_bp)
    app.register_blueprint(courses_bp)
    app.register_blueprint(evaluation_bp)
    app.register_blueprint(fees_bp)
    app.register_blueprint(results_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(notes_bp)

    public_endpoints = {
        "index",
        "about",
        "contact",
        "auth.login",
        "static",
    }

    @app.before_request
    def enforce_auth():
        endpoint = request.endpoint or ""
        if endpoint in public_endpoints or endpoint.startswith("static"):
            return None
        if not session.get("admin_id"):
            return redirect(url_for("auth.login", next=request.path))
        if (
            session.get("role_name") == "READONLY"
            and request.method in ("POST", "PUT", "PATCH", "DELETE")
            and endpoint != "auth.logout"
        ):
            flash("The read-only role cannot change records.", "warning")
            return redirect(request.referrer or url_for("dashboard.dashboard"))
        return None

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/about")
    def about():
        return render_template("about.html")

    @app.route("/contact")
    def contact():
        return render_template("contact.html")

    @app.teardown_appcontext
    def close_mongo(_exc):
        return None

    return app
