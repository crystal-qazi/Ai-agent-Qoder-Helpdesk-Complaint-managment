"""Permission-controlled internal phone directory."""
import csv
import io
from datetime import datetime

from flask import Blueprint, abort, flash, make_response, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import or_

from app.extensions import db
from app.models import Department, PhoneContact

phone_directory_bp = Blueprint("phone_directory", __name__, url_prefix="/directory")


def _require(permission):
    if not current_user.is_authenticated:
        abort(401)
    if not current_user.has_permission(permission):
        abort(403)


def _departments():
    return Department.query.filter_by(is_active=True).order_by(Department.name).all()


@phone_directory_bp.route("/")
@login_required
def index():
    _require("phone_directory.view")
    search = (request.args.get("search") or "").strip()
    department_id = request.args.get("department_id", type=int)
    query = PhoneContact.query.filter_by(is_active=True)
    if search:
        pattern = f"%{search}%"
        query = query.outerjoin(Department).filter(or_(
            PhoneContact.name.ilike(pattern),
            PhoneContact.designation.ilike(pattern),
            PhoneContact.extension.ilike(pattern),
            Department.name.ilike(pattern),
        ))
    if department_id:
        query = query.filter(PhoneContact.department_id == department_id)
    page = request.args.get("page", 1, type=int)
    pagination = query.order_by(PhoneContact.name.asc(), PhoneContact.id.asc()).paginate(
        page=page, per_page=25, error_out=False
    )
    return render_template(
        "phone_directory/index.html", pagination=pagination, contacts=pagination.items,
        departments=_departments(), search=search, department_id=department_id,
    )


@phone_directory_bp.route("/create", methods=["GET", "POST"])
@login_required
def create():
    _require("phone_directory.create")
    departments = _departments()
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        designation = (request.form.get("designation") or "").strip()
        extension = (request.form.get("extension") or "").strip()
        department_id = request.form.get("department_id", type=int)
        department = Department.query.filter_by(id=department_id, is_active=True).first() if department_id else None
        if not extension or (department_id and not department):
            flash("Extension is required. Select a valid department if provided.", "danger")
        elif len(name) > 150 or len(designation) > 120 or len(extension) > 20:
            flash("One or more fields exceed the allowed length.", "danger")
        else:
            contact = PhoneContact(
                name=name or None, designation=designation or None,
                department_id=department.id if department else None, extension=extension,
            )
            contact.created_by_user_id = current_user.id
            contact.updated_by_user_id = current_user.id
            db.session.add(contact)
            db.session.commit()
            flash("Contact created successfully.", "success")
            return redirect(url_for("phone_directory.index"))
    return render_template("phone_directory/form.html", contact=None, departments=departments)


@phone_directory_bp.route("/<int:contact_id>/edit", methods=["GET", "POST"])
@login_required
def edit(contact_id):
    _require("phone_directory.edit")
    contact = PhoneContact.query.filter_by(id=contact_id, is_active=True).first_or_404()
    departments = _departments()
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        designation = (request.form.get("designation") or "").strip()
        extension = (request.form.get("extension") or "").strip()
        department_id = request.form.get("department_id", type=int)
        department = Department.query.filter_by(id=department_id, is_active=True).first() if department_id else None
        if not extension or (department_id and not department):
            flash("Extension is required. Select a valid department if provided.", "danger")
        elif len(name) > 150 or len(designation) > 120 or len(extension) > 20:
            flash("One or more fields exceed the allowed length.", "danger")
        else:
            contact.name = name or None
            contact.designation = designation or None
            contact.extension = extension
            contact.department_id = department.id if department else None
            contact.updated_by_user_id = current_user.id
            contact.version = (contact.version or 0) + 1
            db.session.add(contact)
            db.session.commit()
            flash("Contact updated successfully.", "success")
            return redirect(url_for("phone_directory.index"))
    return render_template("phone_directory/form.html", contact=contact, departments=departments)


@phone_directory_bp.route("/<int:contact_id>/delete", methods=["POST"])
@login_required
def delete(contact_id):
    _require("phone_directory.delete")
    contact = PhoneContact.query.filter_by(id=contact_id, is_active=True).first_or_404()
    contact.is_active = False
    contact.deleted_at = datetime.utcnow()
    contact.deleted_by_user_id = current_user.id
    contact.updated_by_user_id = current_user.id
    db.session.commit()
    flash("Contact deleted.", "success")
    return redirect(url_for("phone_directory.index"))


@phone_directory_bp.route("/export")
@login_required
def export_csv():
    _require("phone_directory.export")
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Name", "Designation", "Department", "Extension"])
    contacts = PhoneContact.query.outerjoin(Department).filter(
        PhoneContact.is_active.is_(True), or_(Department.id.is_(None), Department.is_active.is_(True))
    ).order_by(PhoneContact.name.asc()).all()
    for contact in contacts:
        values = [contact.name or "", contact.designation or "", contact.department.name if contact.department else "", contact.extension]
        writer.writerow([("'" + value) if (value or "").startswith(("=", "+", "-", "@", "\t", "\r")) else value for value in values])
    response = make_response("\ufeff" + output.getvalue())
    response.headers["Content-Type"] = "text/csv; charset=utf-8"
    response.headers["Content-Disposition"] = 'attachment; filename="phone-directory.csv"'
    return response


@phone_directory_bp.route("/import", methods=["GET", "POST"])
@login_required
def import_csv():
    _require("phone_directory.import")
    if request.method == "POST":
        upload = request.files.get("file")
        if not upload or not upload.filename or not upload.filename.lower().endswith(".csv"):
            flash("Please select a CSV file.", "danger")
            return redirect(url_for("phone_directory.import_csv"))
        raw = upload.stream.read(2 * 1024 * 1024 + 1)
        if len(raw) > 2 * 1024 * 1024:
            flash("CSV file exceeds the 2 MB limit.", "danger")
            return redirect(url_for("phone_directory.import_csv"))
        try:
            text = raw.decode("utf-8-sig")
            reader = csv.DictReader(io.StringIO(text))
            required = {"Name", "Designation", "Department", "Extension"}
            if not reader.fieldnames or not required.issubset(set(reader.fieldnames)):
                raise ValueError("CSV headers must be Name, Designation, Department, Extension.")
            departments = {d.name.casefold(): d for d in _departments()}
            rows = []
            for line, row in enumerate(reader, start=2):
                values = {key: (row.get(key) or "").strip() for key in required}
                if not values["Extension"]:
                    raise ValueError(f"Row {line}: Extension is required.")
                department = departments.get(values["Department"].casefold()) if values["Department"] else None
                if values["Department"] and not department:
                    raise ValueError(f'Row {line}: unknown department "{values["Department"]}".')
                if len(values["Name"]) > 150 or len(values["Designation"]) > 120 or len(values["Extension"]) > 20:
                    raise ValueError(f"Row {line}: a field exceeds its maximum length.")
                rows.append(PhoneContact(
                    name=values["Name"] or None, designation=values["Designation"] or None,
                    department_id=department.id if department else None, extension=values["Extension"],
                    created_by_user_id=current_user.id, updated_by_user_id=current_user.id,
                ))
            if not rows:
                raise ValueError("The CSV contains no contacts.")
            db.session.add_all(rows)
            db.session.commit()
            flash(f"Imported {len(rows)} contacts.", "success")
            return redirect(url_for("phone_directory.index"))
        except (UnicodeDecodeError, csv.Error, ValueError) as exc:
            db.session.rollback()
            flash(str(exc), "danger")
    return render_template("phone_directory/import.html")


@phone_directory_bp.route("/template")
@login_required
def csv_template():
    _require("phone_directory.import")
    response = make_response("Name,Designation,Department,Extension\r\n")
    response.headers["Content-Type"] = "text/csv; charset=utf-8"
    response.headers["Content-Disposition"] = 'attachment; filename="phone-directory-template.csv"'
    return response
