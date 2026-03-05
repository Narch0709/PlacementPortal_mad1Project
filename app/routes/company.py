from flask import Blueprint, render_template, redirect, url_for, request, flash, abort
from flask_login import login_required, current_user
from app.models import db, Drive, JobApplication, PlacementRecord, CompanyProfile
from datetime import datetime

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
        flash("Approval required before posting drives.", "warning")
        return redirect(url_for("company.dashboard"))

    if request.method == "POST":
        
        title = request.form.get("title", "").strip()
        description = request.form.get("desc", "").strip()
        criteria = request.form.get("criteria", "").strip()
        ctc = request.form.get("ctc_package", "").strip() 

        
        if not title or not description or not criteria or not ctc:
            flash("All fields, including the CTC package, must be filled.", "danger")
            return redirect(url_for("company.create_drive"))

        try:
            
            new_drive = Drive(
                company_id=current_user.id,
                job_title=title,
                description=description,
                criteria=criteria,
                ctc_package=float(ctc), 
                status="Pending"
            )

            db.session.add(new_drive)
            db.session.commit()

            flash("Drive created and sent for admin approval.", "success")
            return redirect(url_for("company.dashboard"))
            
        except ValueError:
            flash("Please enter a valid number for the CTC package (e.g., 7.5).", "danger")
            return redirect(url_for("company.create_drive"))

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


@company.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    
    if current_user.role != "Company":
        flash("Unauthorized access.", "danger")
        return redirect(url_for("auth.login"))

    
    profile = current_user.company_profile

    if request.method == "POST":
        try:
            
            profile.industry_type = request.form.get("industry_type")
            profile.corporate_website = request.form.get("corporate_website")
            profile.hr_contact_email = request.form.get("hr_contact_email")
            profile.headquarters = request.form.get("headquarters")

            db.session.commit()
            flash("Profile updated successfully!", "success")
            return redirect(url_for("company.profile"))
        except Exception as e:
            db.session.rollback()
            flash("Error updating profile. Please try again.", "danger")

    return render_template("company/profile.html", profile=profile)

@company.route("/update_status/<int:app_id>/<string:new_status>")
@login_required
def update_status(app_id, new_status):
    ensure_company()
    
    valid_statuses = ["Shortlisted", "Selected", "Rejected"]
    if new_status not in valid_statuses:
        flash("Invalid status update.", "danger")
        return redirect(url_for("company.dashboard"))

    application = JobApplication.query.get(app_id)
    if not application:
        flash("Application not found.", "danger")
        return redirect(url_for("company.dashboard"))

    
    if application.target_drive.company_id != current_user.id:
        abort(403)

    application.stage = new_status

    
    if new_status == "Selected":
        
        comp_name = (current_user.company_profile.company_name 
                     if current_user.company_profile 
                     else current_user.username)

        
        existing_record = PlacementRecord.query.filter_by(
            student_id=application.student_id,
            company_name=comp_name
        ).first()

        if not existing_record:
            
            placement = PlacementRecord(
                student_id=application.student_id,
                company_name=comp_name,
                package_lpa=application.target_drive.ctc_package or 0.0,
                placed_at=datetime.utcnow()
                
            )
            db.session.add(placement)

    db.session.commit()
    flash(f"Application status updated to {new_status} successfully!", "success")
    return redirect(request.referrer or url_for("company.dashboard"))