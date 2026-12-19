from app.db import SessionLocal, init_db
from app.models import PollingUnit, Election, FAQ, Announcement, User
from app.auth import hash_password
import csv, pathlib

def seed():
    init_db()
    db = SessionLocal()
    try:
        if db.query(PollingUnit).count() == 0:
            p = pathlib.Path("data/synthetic/polling_units_synthetic.csv")
            if p.exists():
                with open(p, newline="", encoding="utf-8") as f:
                    r = csv.DictReader(f)
                    for row in r:
                        pu = PollingUnit(
                            state=row["state"], lga=row["lga"], ward=row["ward"],
                            name=row["ward"], code=row["pu_id"],
                            registered_voters=int(row["registered_voters"] or 0),
                            lat=6.5 + (hash(row["pu_id"]) % 1000)/200.0,  # synthetic coords near Nigeria
                            lng=3.3 + (hash(row["pu_id"][::-1]) % 1000)/200.0,
                        )
                        db.add(pu)
                print("Seeded polling units")
            else:
                # minimal fallback
                for i in range(5):
                    db.add(PollingUnit(state="Lagos", lga="Ikeja", ward=f"Ward {i}", name=f"PU {i}", code=f"PU-{i:03d}", lat=6.6, lng=3.3))
        if db.query(Election).count() == 0:
            db.add(Election(name="2027 General Election", date="2027-02-27"))
            db.add(Election(name="2024 Edo Governorship (sample)", date="2024-09-21"))
        if db.query(FAQ).count() == 0:
            faqs = [
                ("How do I find my polling unit?", "Use the finder with your state, LGA and ward. Your code is on your voter card."),
                ("How do I get directions?", "Open the map, tap a polling unit marker and choose directions."),
                ("What does needs_review mean?", "The AI or maths check flagged the sheet for a human to check."),
                ("How does Result Trail work?", "Officials submit EC8A photos, the AI reads party votes and checks totals, a reviewer approves, then seniors publish."),
            ]
            for q,a in faqs:
                db.add(FAQ(question=q, answer=a))
        if db.query(Announcement).count() == 0:
            db.add(Announcement(title="Result Trail pilot", body="Demo data is synthetic plus six real-form samples in data/ec8a_samples."))
        if not db.query(User).filter_by(email="admin@resulttrail.ng").first():
            db.add(User(email="admin@resulttrail.ng", password_hash=hash_password("Admin123!"), full_name="Admin", role="admin", is_verified_official=True))
        if not db.query(User).filter_by(email="senior@resulttrail.ng").first():
            db.add(User(email="senior@resulttrail.ng", password_hash=hash_password("Senior123!"), full_name="Senior Reviewer", role="senior", is_verified_official=True))
        db.commit()
        print("Seed done")
        # made-up voter register for the polling-unit finder
        try:
            from app.seed_voters import seed_voters
            n = seed_voters(db)
            if n:
                print(f"Seeded {n} demo voters")
        except Exception as e:
            db.rollback()
            print(f"Voter seed skipped: {e}")
        # idempotent demo seed for RT-001..RT-008 (FK-correct, labeled synthetic)
        try:
            from app.seed_demo import seed_demo as _seed_demo
            _seed_demo(db)
        except Exception as e:
            db.rollback()
            print(f"Demo seed skipped: {e}")
        else:
            try:
                db.commit()
            except Exception as e:
                print(f"Demo seed commit skipped: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    seed()
