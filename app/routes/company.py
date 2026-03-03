from flask import Blueprint, render_template, redirect, url_for, request, flash, abort
from flask_login import login_required, current_user
from app.models import db, Drive, JobApplication

company = Blueprint("company", __name__)


def ensure_company():
    if current_user.role != "Company":
        abort(403)


@company.route("/dashboard")
@login_required
def dashboard():
    ensure_company()

    company_drives = Drive.query.filter(
        Drive.company_id == current_user.id
    ).all()

    
    comp_name = current_user.company_profile.company_name if current_user.company_profile else current_user.username

    return render_template(
        "company/dashboard.html",
        drives=company_drives,
        company_name=comp_name
    )


@company.route("/create_drive", methods=["GET", "POST"])
@login_required
def create_drive():
    ensure_company()

    if not current_user.is_approved:
        flash("Approval required before posting drives.")
        return redirect(url_for("company.dashboard"))

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("desc", "").strip()
        criteria = request.form.get("criteria", "").strip()

        if not title or not description or not criteria:
            flash("All fields must be filled.")
            return redirect(url_for("company.create_drive"))

        new_drive = Drive(
            company_id=current_user.id,
            job_title=title,
            description=description,
            criteria=criteria,
            status="Pending"
        )

        db.session.add(new_drive)
        db.session.commit()

        flash("Drive created and sent for approval.")
        return redirect(url_for("company.dashboard"))

    return render_template("company/create_drive.html")


@company.route("/view_applicants/<int:drive_id>")
@login_required
def view_applicants(drive_id):
    ensure_company()

    drive = Drive.query.filter_by(
        id=drive_id,
        company_id=current_user.id
    ).first()

    if not drive:
        flash("Drive not found.")
        return redirect(url_for("company.dashboard"))

    drive_applications = JobApplication.query.filter(
        JobApplication.drive_id == drive_id
    ).all()

    return render_template(
        "company/applicants.html",
        applicants=drive_applications,
        drive=drive
    )


@company.route("/update_status/<int:app_id>/<string:new_status>")
@login_required
def update_status(app_id, new_status):
    ensure_company()

    valid_statuses = ["Shortlisted", "Selected", "Rejected"]

    if new_status not in valid_statuses:
        flash("Invalid status update.")
        return redirect(url_for("company.dashboard"))

    application = JobApplication.query.get(app_id)

    if not application:
        flash("Application not found.")
        return redirect(url_for("company.dashboard"))

    
    if application.target_drive.company_id != current_user.id:
        abort(403)

    
    application.stage = new_status
    db.session.commit()

    flash(f"Application status updated to {new_status}.")
    return redirect(request.referrer or url_for("company.dashboard"))