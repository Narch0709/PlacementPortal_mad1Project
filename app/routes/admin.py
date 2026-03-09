from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app.models import User, Drive, JobApplication, StudentProfile, CompanyProfile, PlacementRecord, db
from functools import wraps
from datetime import datetime

admin = Blueprint('admin', __name__)


def admin_required(func):
    @wraps(func)
    def secured_view(*args, **kwargs):
        if not current_user.is_authenticated:
            return redirect(url_for('auth.login'))
        if current_user.role != "Admin":
            abort(403)
        return func(*args, **kwargs)
    return secured_view


@admin.route("/dashboard")
@login_required
@admin_required
def dashboard():
    
    stats = {
        "students": User.query.filter_by(role="Student").count(),
        "companies": User.query.filter_by(role="Company", is_approved=True).count(),
        "drives": Drive.query.filter_by(status="Approved").count(),
        "applications": JobApplication.query.count()
    }
    
    
    pending_companies = User.query.filter_by(role="Company", is_approved=False).all()
    pending_drives = Drive.query.filter_by(status="Pending").all()
    
    
    recent_apps = JobApplication.query.order_by(JobApplication.id.desc()).limit(5).all()
    
    return render_template(
        "admin/dashboard.html",
        stats=stats,
        pending_companies=pending_companies,
        pending_drives=pending_drives,
        recent_apps=recent_apps
    )


@admin.route("/pending-approvals")
@login_required
def pending_approvals():
    if current_user.role != "Admin":
        abort(403)
        
    
    pending_companies = User.query.filter_by(role="Company", is_approved=False).all()
    pending_drives = Drive.query.filter_by(status="Pending").all()
    return render_template(
    "admin/pending_approvals.html", 
    companies=pending_companies, 
    pending_drives=pending_drives)

@admin.route("/approve-user/<int:user_id>", methods=["GET", "POST"])
@login_required
def approve_user(user_id):
    if current_user.role != "Admin":
        abort(403)
    
    user = User.query.get_or_404(user_id)
    user.is_approved = True
    db.session.commit()
    
    flash(f"Account for {user.username} has been verified and approved.", "success")
    return redirect(url_for("admin.pending_approvals"))

@admin.route("/reject-user/<int:user_id>", methods=["GET", "POST"])
@login_required
def reject_user(user_id):
    if current_user.role != "Admin":
        abort(403)
    
    user = User.query.get_or_404(user_id)
    
    
    if user.company_profile:
        db.session.delete(user.company_profile)
    db.session.delete(user)
    db.session.commit()
    
    flash("Registration request rejected and removed.", "warning")
    return redirect(url_for("admin.pending_approvals"))


@admin.route("/reject_company/<int:user_id>")
@login_required
@admin_required
def reject_company(user_id):
    company = User.query.filter_by(id=user_id, role="Company").first_or_404()
    
    
    if company.company_profile:
        db.session.delete(company.company_profile)
        
    db.session.delete(company)
    db.session.commit()
    flash("Company registration rejected and account removed.", "warning")
    return redirect(url_for("admin.pending_approvals"))


@admin.route("/placement-history")
@login_required
@admin_required
def placement_history():
    
    history_data = PlacementRecord.query.order_by(PlacementRecord.id.desc()).all()
    
    return render_template("admin/placement_history.html", history=history_data)

@admin.route("/approve_company/<int:user_id>")
@login_required
@admin_required
def approve_company(user_id):
    company = User.query.filter_by(id=user_id, role="Company").first()
    if not company:
        flash("Invalid company reference.", "danger")
        return redirect(url_for("admin.pending_approvals"))

    company.is_approved = True
    db.session.commit()
    flash(f"Company '{company.username}' approved successfully!", "success")
    return redirect(url_for("admin.pending_approvals"))

@admin.route("/approve_drive/<int:drive_id>")
@login_required
@admin_required
def approve_drive(drive_id):
    drive = Drive.query.get(drive_id)
    if not drive:
        flash("Drive not found.", "danger")
        return redirect(url_for("admin.pending_approvals"))

    drive.status = "Approved"
    db.session.commit()
    flash(f"Drive for {drive.job_title} has been approved.", "success")
    return redirect(url_for("admin.pending_approvals"))

@admin.route("/reject_drive/<int:drive_id>")
@login_required
@admin_required
def reject_drive(drive_id):
    drive = Drive.query.get_or_404(drive_id)
    db.session.delete(drive)
    db.session.commit()
    flash(f"Drive for {drive.job_title} has been rejected and removed.", "warning")
    return redirect(url_for("admin.pending_approvals"))


@admin.route("/search", methods=["GET", "POST"])
@login_required
@admin_required
def search():
    matched_users = []
    query_text = ""

    if request.method == "POST":
        query_text = request.form.get("query", "").strip()
        if query_text:
            matched_users = User.query.join(StudentProfile, isouter=True).join(CompanyProfile, isouter=True).filter(
                (User.username.ilike(f"%{query_text}%")) | 
                (StudentProfile.full_name.ilike(f"%{query_text}%")) | 
                (CompanyProfile.company_name.ilike(f"%{query_text}%"))
            ).all()

    return render_template("admin/search.html", results=matched_users, query=query_text)

@admin.route("/blacklist/<int:user_id>")
@login_required
@admin_required
def blacklist(user_id):
    target_user = User.query.get(user_id)
    if not target_user:
        flash("User not found.", "danger")
        return redirect(url_for("admin.search"))

    target_user.is_blacklisted = not target_user.is_blacklisted
    db.session.commit()
    status = "blacklisted" if target_user.is_blacklisted else "restored"
    flash(f"User {target_user.username} has been {status}.", "warning")
    return redirect(url_for("admin.search"))


@admin.route("/confirm_placement/<int:app_id>")
@login_required
@admin_required
def confirm_placement(app_id):
    application = JobApplication.query.get(app_id)
    if not application:
        flash("Application record not found.", "danger")
        return redirect(url_for("admin.dashboard"))

    
    new_placement = PlacementRecord(
        student_id=application.student_id,
        drive_id=application.drive_id,
        annual_ctc=7.5, 
        joining_date=datetime.utcnow().date()
    )

    application.stage = "Placed"
    db.session.add(new_placement)
    db.session.commit()

    flash("Placement confirmed successfully!", "success")
    return redirect(url_for("admin.placement_history"))


@admin.app_context_processor
def inject_pending_counts():
    if current_user.is_authenticated and current_user.role == 'Admin':
        c_count = User.query.filter_by(role="Company", is_approved=False).count()
        d_count = Drive.query.filter_by(status="Pending").count()
        return dict(pending_total=c_count + d_count)
    return dict(pending_total=0)