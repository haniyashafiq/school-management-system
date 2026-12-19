from sqlalchemy import text
from sqlalchemy.exc import DBAPIError, IntegrityError

from .models import db


class ProcedureError(RuntimeError):
    """Raised when a PostgreSQL procedure or trigger rejects the change."""


def call_procedure(name: str, **params):
    placeholders = ", ".join(f":{key}" for key in params)
    try:
        db.session.execute(text(f"CALL {name}({placeholders})"), params)
        db.session.commit()
    except (IntegrityError, DBAPIError) as exc:
        db.session.rollback()
        orig = getattr(exc, "orig", exc)
        raise ProcedureError(str(orig).split("\n")[0]) from exc


def rows(sql: str, **params):
    return db.session.execute(text(sql), params).mappings().all()


def scalar(sql: str, **params):
    return db.session.execute(text(sql), params).scalar()
