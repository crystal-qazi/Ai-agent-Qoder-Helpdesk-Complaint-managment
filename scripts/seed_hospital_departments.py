"""Idempotently import the supplied hospital department directory.

Run after configuring the target database:
    python scripts/seed_hospital_departments.py
    python scripts/seed_hospital_departments.py --production

This script inserts missing department names only. It never drops or alters records.
"""
import argparse
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
sys.path.insert(0, str(ROOT))

from app import create_app
from app.extensions import db
from app.models import Department

DEPARTMENT_NAMES = [
    "Liaquat National Medical College",
    "Anatomy Dept",
    "Physiology Dept",
    "Library",
    "Biochemistry Dept",
    "Community Medicine Dept",
    "Obs And Gynae Dept",
    "Pharmacacology Dept",
    "Forensic Medicine Dept",
    "School Of Medical Technology",
    "Pathology Dept",
    "Hr-Department",
    "Human Resource Dept",
    "Neuro Surgery Ward",
    "Lab Services",
    "Purchase Office",
    "Oncology Ward",
    "Hall - C",
    "Store - Stationary (Publications)",
    "Inventory",
    "Others",
    "Pharmacy Dept",
    "Store - Inventory",
    "Ophthalmology Ward",
    "Purchase - Genereal",
    "Obs And Gynae",
    "Radiology",
    "Paediatric Surgery Ward",
    "Security Dept",
    "It Department",
    "Telecommunication Dept",
    "Doctor's Mess",
    "Medical College, Student Hostel",
    "Information Technology",
    "Food Services And Nutrition Dept",
    "Lnmc",
    "College Of Nursing",
    "Gastroentology Department",
    "Opd",
    "Controllers, Secretary Hospital,",
    "Audit Dept",
    "Plastic Surgery Ward",
    "Engineering Dept",
    "Psychiatry Ward",
    "Marketing Department",
    "Store - Pharmacy",
    "Principals, Coordinator And",
    "Nursing Dept",
    "Company Billing",
    "Finance",
    "Audit",
    "Legder Dept",
    "Statistics Dept",
    "Inventory Dept",
    "Physiotherapy Dept",
    "Billing And Cash Dept",
    "Admission Office",
    "Electrical Engineering Dept",
    "Medical, Surgical And Allied Services",
    "Paediatric Medicine Ward",
    "Male Medical Ward",
    "Female Medical Ward",
    "Adminstrative",
    "Time Office",
    "House Keeping Dept",
    "Medical And Surgical Opd's",
    "Pharmacy",
    "Adminstration Office",
    "Radiology Department",
    "Special - 1",
    "Nephrology Ward",
    "Academic Council",
    "Telecommunication Dept.",
    "Surgical Intensive Care Unit And Hdu",
    "Director Finance",
    "Neurology Ward",
    "Payroll Department - Hr",
    "Finance Dept",
    "Accident And Emergency",
    "Purchase Dept",
    "Budgeting & Costing",
    "Cardiology Department",
    "Purchase - Medicine",
    "Liaquat National Hospital Residents",
    "Opd Office",
    "Social Services Dept",
    "Onco. Daycare",
    "Medical Director's Office",
    "Legal And Industrial Relations (Ir) Dept",
    "Corporate Billing",
    "Da Office",
    "Neurology",
    "Store - Stationary",
    "Store - Med. Equipments",
    "Nursing Hostel Block (B)",
    "Duty Adminstrator",
    "Research And Skill Development Center",
    "Orthopedics Ward",
    "Physiotheropy",
    "Neurosurgery & Dental",
    "Special Ward I",
    "Nursing Hostel Block (B) Girls",
    "Urology Ward",
    "General Surgery Ward",
    "Health Care Education Dept",
    "Billing Dept.",
    "Chief Internal Auditor",
    "Nursing Hostel Block (A)",
    "Anasthesia Department",
    "Special Ward Ii",
    "Operation Theatures",
    "School Of Diagnostic Lab Sciences (Sdls)",
    "Laboratory",
    "Hod's, Clinical",
    "Store - Laboratory",
    "Guest House",
    "Bio Medical Engineering Dept",
    "Special -Iii"
]

def main():
    parser = argparse.ArgumentParser(description="Import hospital departments.")
    parser.add_argument(
        "--production",
        action="store_true",
        help="Target the production database instead of development.",
    )
    args = parser.parse_args()
    environment = "production" if args.production else "development"
    expected_database = "Helpdesk_qoder_prod" if args.production else "helpdesk_qoder_dev"
    app = create_app(environment)

    with app.app_context():
        with db.engine.connect() as conn:
            actual_database = conn.exec_driver_sql("SELECT DATABASE()").scalar()
        if actual_database != expected_database:
            raise SystemExit(
                f"Wrong database: connected to {actual_database!r}; "
                f"expected {expected_database!r}. No data was written."
            )

        inserted = []
        existing = []
        for index, name in enumerate(DEPARTMENT_NAMES, start=1):
            department = Department.query.filter(
                db.func.lower(Department.name) == name.lower()
            ).first()
            if department:
                existing.append(name)
                continue

            code_number = index
            code = f"LNH{code_number:03d}"
            while Department.query.filter_by(code=code).first():
                code_number += len(DEPARTMENT_NAMES)
                code = f"LNH{code_number:03d}"

            db.session.add(Department(
                name=name,
                code=code,
                description="Imported from the supplied hospital department list.",
                sort_order=1000 + index,
            ))
            inserted.append(name)

        db.session.commit()
        print(f"Target database: {actual_database}")
        print(f"New departments inserted: {len(inserted)}")
        print(f"Already present (skipped): {len(existing)}")
        if inserted:
            print("Inserted departments:")
            for name in inserted:
                print(f"  - {name}")

if __name__ == "__main__":
    main()
