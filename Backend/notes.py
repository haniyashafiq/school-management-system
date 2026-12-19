from datetime import datetime, timezone

from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for

from .auth import admin_required, login_required
from .models import Student

notes_bp = Blueprint("notes", __name__, url_prefix="/notes")


def _col():
    return current_app.mongo_db["student_notes"]


def _logs():
    return current_app.mongo_db["activity_logs"]


@notes_bp.route("/")
@login_required
def list_notes():
    student_id = request.args.get("student_id", "").strip()
    query = {}
    if student_id.isdigit():
        query["student_id"] = int(student_id)
    notes = list(_col().find(query).sort("created_at", -1).limit(100))
    pipeline = [
        {"$group": {"_id": "$student_id", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 15},
    ]
    agg = list(_col().aggregate(pipeline))
    return render_template(
        "notes.html",
        notes=notes,
        agg=agg,
        students=Student.query.filter_by(is_archived=False).order_by(Student.last_name).limit(200).all(),
        student_id=student_id,
    )


@notes_bp.route("/add", methods=["POST"])
@admin_required
def add_note():
    doc = {
        "student_id": int(request.form["student_id"]),
        "author": request.form.get("author") or "admin",
        "note_type": request.form.get("note_type") or "general",
        "body": request.form["body"],
        "tags": [t.strip() for t in request.form.get("tags", "").split(",") if t.strip()],
        "created_at": datetime.now(timezone.utc),
    }
    _col().insert_one(doc)
    _logs().insert_one(
        {
            "event": "note_added",
            "student_id": doc["student_id"],
            "actor": doc["author"],
            "created_at": doc["created_at"],
        }
    )
    flash("Note stored in MongoDB.", "success")
    return redirect(url_for("notes.list_notes", student_id=doc["student_id"]))
