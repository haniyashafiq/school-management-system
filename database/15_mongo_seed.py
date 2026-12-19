"""Load MongoDB notes and activity logs for Labs 12-13."""
from __future__ import annotations

import os
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

from dotenv import load_dotenv
from pymongo import ASCENDING, MongoClient

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
EVIDENCE = ROOT / "evidence"
EVIDENCE.mkdir(exist_ok=True)

TYPES = ["behaviour", "medical", "academic", "general", "meeting"]
TAGS = ["urgent", "parent", "counselor", "sports", "exam", "attendance"]


def main() -> None:
    uri = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
    dbname = os.environ.get("MONGO_DB", "school_sms")
    client = MongoClient(uri)
    db = client[dbname]
    notes = db["student_notes"]
    logs = db["activity_logs"]
    notes.delete_many({})
    logs.delete_many({})

    rng = random.Random(470)
    now = datetime.now(timezone.utc)
    note_docs = []
    log_docs = []
    for i in range(1, 121):
        student_id = 1 + (i % 30)
        created = now - timedelta(days=rng.randint(0, 40), hours=rng.randint(0, 20))
        note_docs.append(
            {
                "student_id": student_id,
                "author": rng.choice(["admin", "viewer", "counselor"]),
                "note_type": rng.choice(TYPES),
                "body": f"Seed note {i} for student {student_id}. Follow up if the pattern continues.",
                "tags": rng.sample(TAGS, k=2),
                "created_at": created,
            }
        )
        log_docs.append(
            {
                "event": rng.choice(["login", "note_added", "fee_viewed", "report_exported"]),
                "student_id": student_id,
                "actor": rng.choice(["admin", "viewer"]),
                "created_at": created,
            }
        )
    notes.insert_many(note_docs)
    logs.insert_many(log_docs)
    notes.create_index([("student_id", ASCENDING), ("created_at", ASCENDING)])
    notes.create_index([("note_type", ASCENDING)])
    logs.create_index([("created_at", ASCENDING)])
    logs.create_index([("event", ASCENDING)])

    per_student = list(
        notes.aggregate(
            [
                {"$group": {"_id": "$student_id", "count": {"$sum": 1}}},
                {"$sort": {"count": -1}},
                {"$limit": 8},
            ]
        )
    )
    per_day = list(
        logs.aggregate(
            [
                {
                    "$group": {
                        "_id": {
                            "$dateToString": {"format": "%Y-%m-%d", "date": "$created_at"}
                        },
                        "events": {"$sum": 1},
                    }
                },
                {"$sort": {"_id": 1}},
            ]
        )
    )
    lines = [
        "Embedding vs referencing: each note stores student_id as a reference to PostgreSQL student.",
        "A note is not embedded in the student row because attendance, fees and results already live in 3NF tables.",
        "Tags are embedded in the note because they are small, always read with the note, and have no independent lifecycle.",
        f"student_notes count: {notes.count_documents({})}",
        f"activity_logs count: {logs.count_documents({})}",
        f"notes per student (top): {per_student}",
        f"events per day (sample): {per_day[:8]}",
    ]
    text = "\n".join(lines) + "\n"
    (EVIDENCE / "mongo_aggregation.txt").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
