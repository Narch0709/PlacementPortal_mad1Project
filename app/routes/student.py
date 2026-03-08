import os
from flask import Blueprint, render_template, request, flash, redirect, url_for, abort, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app.models import Drive, JobApplication, db

student = Blueprint("student", __name__)


def ensure_student():
    if current_user.role != "Student":
        abort(403)


@student.route("/dashboard")
@login_required
def dashboard():
    ensure_student()

    available_drives = Drive.query.filter(
        Drive.status == "Approved"
    ).all()

    return render_template(
        "student/dashboard.html",
        drives=available_drives
    )


@student.route("/apply/<int:drive_id>", methods=["POST"])
@login_required
def apply(drive_id):
    ensure_student()

    drive = Drive.query.filter_by(id=drive_id, status="Approved").first()

    if not drive:
        flash("Drive not available.")
        return redirect(url_for("student.dashboard"))

    existing_application = JobApplication.query.filter(
        JobApplication.student_id == current_user.id,
        JobApplication.drive_id == drive_id
    ).first()

    if existing_application:
        flash("You have already applied to this drive.")
        return redirect(url_for("student.dashboard"))
    
    if not current_user.student_profile or not current_user.student_profile.cgpa:
        flash("Please complete your profile (CGPA, Skills) before applying.", "warning")
        return redirect(url_for("student.profile"))

    new_application = JobApplication(
        student_id=current_user.id,
        drive_id=drive_id
    )

    db.session.add(new_application)
    db.session.commit()

    flash("Application submitted successfully.")
    return redirect(url_for("student.dashboard"))


@student.route("/history")
@login_required
def history():
    ensure_student()

    student_applications = JobApplication.query.filter(
        JobApplication.student_id == current_user.id
    ).all()

    return render_template(
        "student/history.html",
        applications=student_applications
    )


@student.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    ensure_student()
    from app.models import StudentProfile
    profile = StudentProfile.query.filter_by(user_id=current_user.id).first()

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        department = request.form.get("department", "").strip()
        skills = request.form.get("skills", "").strip()
        cgpa_input = request.form.get("cgpa", "").strip()
        grad_year_input = request.form.get("graduation_year", "").strip()
        ssc_input = request.form.get("ssc_percent", "").strip()
        hsc_input = request.form.get("hsc_percent", "").strip()

        try:
            cgpa_value = float(cgpa_input) if cgpa_input else 0.0
            graduation_year_value = int(grad_year_input) if grad_year_input else None
            ssc_value = float(ssc_input) if ssc_input else 0.0
            hsc_value = float(hsc_input) if hsc_input else 0.0
        except ValueError:
            flash("Invalid numeric input. Please enter numbers for CGPA and Percentages.", "danger")
            return redirect(url_for("student.profile"))

        # Update basic info
        profile.full_name = full_name
        profile.department = department
        profile.skills = skills
        profile.cgpa = cgpa_value
        profile.graduation_year = graduation_year_value
        profile.ssc_percent = ssc_value
        profile.hsc_percent = hsc_value

        # Handle File Upload
        if 'resume' in request.files:
            file = request.files['resume']

            if file and file.filename != '':
                filename = secure_filename(f"user_{current_user.id}_{file.filename}")

                upload_path = os.path.join(current_app.root_path, 'static', 'resumes')
                if not os.path.exists(upload_path):
                    os.makedirs(upload_path)

                file.save(os.path.join(upload_path, filename))

                # update resume only if new file uploaded
                profile.resume_path = filename
                print(f"DEBUG: Saved {filename} to database for user {current_user.id}") # Add this

        db.session.commit()

        # reload fresh profile from DB
        profile = StudentProfile.query.filter_by(user_id=current_user.id).first()

        flash("Profile updated successfully! Recruiters can now see your latest details.", "success")
        return render_template("student/profile.html", profile=profile)

    return render_template("student/profile.html", profile=profile)