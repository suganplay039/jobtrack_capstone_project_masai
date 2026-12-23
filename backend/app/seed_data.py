from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Application, Company

COMPANIES = [
    ("Zomato", "Gurugram"),
    ("Razorpay", "Bengaluru"),
    ("Swiggy", "Bengaluru"),
    ("Freshworks", "Chennai"),
    ("Postman", "Bengaluru"),
]
# (company_name, role, status, applied_on, salary_lpa, notes)
APPLICATIONS = [
    ("Zomato", "Frontend Developer", "applied", "2026-11-03", 12.0, "Referred by a senior"),
    ("Zomato", "Backend Developer", "rejected", "2026-10-21", 14.0, ""),
    ("Razorpay", "Full Stack Developer", "interviewing", "2026-11-10", 18.0, "Round 2 on Monday"),
    ("Razorpay", "SDE Intern", "offer", "2026-09-30", 6.0, "Stipend per month converted to LPA"),
    ("Swiggy", "Frontend Developer", "applied", "2026-11-18", 11.5, ""),
    ("Swiggy", "Python Developer", "interviewing", "2026-11-05", 13.0, "Take-home assignment due Friday"),
    ("Swiggy", "SDE 1", "rejected", "2026-10-12", 16.0, ""),
    ("Freshworks", "Full Stack Developer", "applied", "2026-11-20", 10.0, ""),
    ("Freshworks", "QA Engineer", "offer", "2026-10-25", 8.5, "Joining date to be confirmed"),
    ("Postman", "Frontend Developer", "interviewing", "2026-11-12", 15.0, "System design round pending"),
    ("Postman", "API Developer", "applied", "2026-11-22", 14.5, ""),
    ("Postman", "SDE Intern", "rejected", "2026-09-18", 5.0, ""),
]


def seed_database(db: Session) -> bool:
    """Seed once: only when the companies table is empty. Returns True if it seeded."""
    if db.scalar(select(func.count(Company.id))):
        return False

    ids = {}
    for name, city in COMPANIES:
        company = Company(name=name, city=city)
        db.add(company)
        db.flush()  # assigns ids 1..5 in list order
        ids[name] = company.id

    for company_name, role, status, applied_on, salary_lpa, notes in APPLICATIONS:
        db.add(
            Application(
                company_id=ids[company_name],
                role=role,
                status=status,
                applied_on=date.fromisoformat(applied_on),
                salary_lpa=salary_lpa,
                notes=notes,
            )
        )
    db.commit()
    return True
