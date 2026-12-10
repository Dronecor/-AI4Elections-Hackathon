from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

DATABASE_URL = "sqlite:///./result_trail.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def _migrate_sqlite_add_columns():
    """Additive SQLite migration: add any columns that exist in the model
    but not yet in the on-disk DB. Preserves all existing rows.
    create_all() creates missing *tables* but does not add missing *columns*
    to existing tables, so we patch here.
    """
    from sqlalchemy import inspect, text
    inspector = inspect(engine)
    # AuditLog new columns
    try:
        cols = {c["name"] for c in inspector.get_columns("audit_logs")}
        audit_to_add = {
            "entity_type": "ALTER TABLE audit_logs ADD COLUMN entity_type VARCHAR",
            "entity_id": "ALTER TABLE audit_logs ADD COLUMN entity_id VARCHAR",
            "previous_value": "ALTER TABLE audit_logs ADD COLUMN previous_value TEXT",
            "new_value": "ALTER TABLE audit_logs ADD COLUMN new_value TEXT",
            "reason": "ALTER TABLE audit_logs ADD COLUMN reason TEXT",
            "target_id": "ALTER TABLE audit_logs ADD COLUMN target_id VARCHAR",
            "target_type": "ALTER TABLE audit_logs ADD COLUMN target_type VARCHAR",
        }
        with engine.begin() as conn:
            for col, ddl in audit_to_add.items():
                if col not in cols:
                    try:
                        conn.execute(text(ddl))
                    except Exception:
                        pass
    except Exception:
        pass
    # Flags new columns for router compatibility
    try:
        cols = {c["name"] for c in inspector.get_columns("flags")}
        flag_to_add = {
            "flag_type": "ALTER TABLE flags ADD COLUMN flag_type VARCHAR",
            "title": "ALTER TABLE flags ADD COLUMN title VARCHAR",
            "description": "ALTER TABLE flags ADD COLUMN description TEXT",
            "evidence": "ALTER TABLE flags ADD COLUMN evidence JSON",
            "field": "ALTER TABLE flags ADD COLUMN field VARCHAR",
            "expected_value": "ALTER TABLE flags ADD COLUMN expected_value TEXT",
            "actual_value": "ALTER TABLE flags ADD COLUMN actual_value TEXT",
            "confidence": "ALTER TABLE flags ADD COLUMN confidence FLOAT",
            "assigned_reviewer_id": "ALTER TABLE flags ADD COLUMN assigned_reviewer_id INTEGER",
            "category": "ALTER TABLE flags ADD COLUMN category VARCHAR",
            "check_name": "ALTER TABLE flags ADD COLUMN check_name VARCHAR",
            "expected": "ALTER TABLE flags ADD COLUMN expected TEXT",
            "actual": "ALTER TABLE flags ADD COLUMN actual TEXT",
            "detail": "ALTER TABLE flags ADD COLUMN detail JSON",
            "difference": "ALTER TABLE flags ADD COLUMN difference TEXT",
            "message": "ALTER TABLE flags ADD COLUMN message TEXT",
            "assigned_to": "ALTER TABLE flags ADD COLUMN assigned_to INTEGER",
            "resolved": "ALTER TABLE flags ADD COLUMN resolved BOOLEAN",
        }
        with engine.begin() as conn:
            for col, ddl in flag_to_add.items():
                if col not in cols:
                    try:
                        conn.execute(text(ddl))
                    except Exception:
                        pass
    except Exception:
        pass
    # ReviewRecords dual columns
    try:
        cols = {c["name"] for c in inspector.get_columns("review_records")}
        rev_to_add = {
            "decision": "ALTER TABLE review_records ADD COLUMN decision VARCHAR",
            "comment": "ALTER TABLE review_records ADD COLUMN comment TEXT",
            "action": "ALTER TABLE review_records ADD COLUMN action VARCHAR",
            "reason": "ALTER TABLE review_records ADD COLUMN reason TEXT",
            "corrected_data": "ALTER TABLE review_records ADD COLUMN corrected_data JSON",
        }
        with engine.begin() as conn:
            for col, ddl in rev_to_add.items():
                if col not in cols:
                    try:
                        conn.execute(text(ddl))
                    except Exception:
                        pass
    except Exception:
        pass
    # PublicationRecords dual columns
    try:
        cols = {c["name"] for c in inspector.get_columns("publication_records")}
        pub_to_add = {
            "published_by": "ALTER TABLE publication_records ADD COLUMN published_by INTEGER",
            "published_at": "ALTER TABLE publication_records ADD COLUMN published_at DATETIME",
            "publication_status": "ALTER TABLE publication_records ADD COLUMN publication_status VARCHAR",
            "publication_note": "ALTER TABLE publication_records ADD COLUMN publication_note TEXT",
            "publisher_id": "ALTER TABLE publication_records ADD COLUMN publisher_id INTEGER",
            "action": "ALTER TABLE publication_records ADD COLUMN action VARCHAR",
            "detail": "ALTER TABLE publication_records ADD COLUMN detail TEXT",
        }
        with engine.begin() as conn:
            for col, ddl in pub_to_add.items():
                if col not in cols:
                    try:
                        conn.execute(text(ddl))
                    except Exception:
                        pass
    except Exception:
        pass
    # Submissions new columns
    try:
        cols = {c["name"] for c in inspector.get_columns("submissions")}
        subs_to_add = {
            "approved_by": "ALTER TABLE submissions ADD COLUMN approved_by INTEGER",
            "approved_at": "ALTER TABLE submissions ADD COLUMN approved_at DATETIME",
            "published_by": "ALTER TABLE submissions ADD COLUMN published_by INTEGER",
            "published_at": "ALTER TABLE submissions ADD COLUMN published_at DATETIME",
            "approval_note": "ALTER TABLE submissions ADD COLUMN approval_note TEXT",
            "publication_note": "ALTER TABLE submissions ADD COLUMN publication_note TEXT",
            "review_note": "ALTER TABLE submissions ADD COLUMN review_note TEXT",
        }
        with engine.begin() as conn:
            for col, ddl in subs_to_add.items():
                if col not in cols:
                    try:
                        conn.execute(text(ddl))
                    except Exception:
                        pass
    except Exception:
        pass
    # Indexes
    with engine.begin() as conn:
        for idx_ddl in (
            "CREATE INDEX IF NOT EXISTS ix_audit_logs_entity_id ON audit_logs (entity_id)",
            "CREATE INDEX IF NOT EXISTS ix_audit_logs_entity_type ON audit_logs (entity_type)",
            "CREATE INDEX IF NOT EXISTS ix_audit_logs_action ON audit_logs (action)",
            "CREATE INDEX IF NOT EXISTS ix_audit_logs_target ON audit_logs (target)",
            "CREATE INDEX IF NOT EXISTS ix_submissions_status ON submissions (status)",
            "CREATE INDEX IF NOT EXISTS ix_submissions_image_hash ON submissions (image_hash)",
            "CREATE INDEX IF NOT EXISTS ix_flags_submission_id ON flags (submission_id)",
            "CREATE INDEX IF NOT EXISTS ix_flags_status ON flags (status)",
            "CREATE INDEX IF NOT EXISTS ix_flags_flag_type ON flags (flag_type)",
            "CREATE INDEX IF NOT EXISTS ix_flags_severity ON flags (severity)",
            "CREATE INDEX IF NOT EXISTS ix_review_records_submission_id ON review_records (submission_id)",
            "CREATE INDEX IF NOT EXISTS ix_publication_records_submission_id ON publication_records (submission_id)",
        ):
            try:
                conn.execute(text(idx_ddl))
            except Exception:
                pass


def init_db():
    from app import models  # noqa: F401
    try:
        Base.metadata.create_all(bind=engine)
    except Exception as e:
        # Render reuses cached disk — index may already exist from previous deploy
        if "already exists" not in str(e):
            raise
    _migrate_sqlite_add_columns()
