from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_required, current_user
from app.models import User, StudentProfile, CompanyProfile, db

auth = Blueprint("auth", __name__)

@auth.route("/")
def index():
    return redirect(url_for("auth.login"))

@auth.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        role = request.form.get("role")
        display_name = request.form.get("display_name", "").strip()
        
        register_number = request.form.get("register_number", "").strip()
        department = request.form.get("department", "")

        # --- ADDED: Capture these for Company Visibility ---
        corporate_website = request.form.get("corporate_website", "").strip()
        industry_type = request.form.get("industry_type", "").strip()

        if role == "Student" and not register_number:
            flash("Register Number is required for students.", "danger")
            return redirect(url_for("auth.register"))

        if User.query.filter_by(username=username).first():
            flash("Username already taken.", "warning")
            return redirect(url_for("auth.register"))

        if role == "Student":
            if StudentProfile.query.filter_by(register_number=register_number).first():
                flash("Register Number already exists.", "danger")
                return redirect(url_for("auth.register"))

        try:
            new_user = User(
                username=username,
                password=generate_password_hash(password),
                role=role,
                is_approved=(True if role == "Student" else False)
            )
            db.session.add(new_user)
            db.session.flush() 

            if role == "Student":
                new_profile = StudentProfile(
                    user_id=new_user.id, 
                    full_name=display_name,
                    register_number=register_number,
                    department=department           
                )
            else:
                # --- UPDATED: Passing the new fields into the Profile ---
                new_profile = CompanyProfile(
                    user_id=new_user.id, 
                    company_name=display_name,
                    corporate_website=corporate_website, # Added this
                    industry_type=industry_type          # Added this
                )
            
            db.session.add(new_profile)
            db.session.commit()
            flash("Registration successful!", "success")
            return redirect(url_for("auth.login"))

        except Exception as e:
            db.session.rollback()
            flash(f"Error: {str(e)}", "danger")
            return redirect(url_for("auth.register"))

    return render_template("register.html")

@auth.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect_dashboard(current_user.role)

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = User.query.filter_by(username=username).first()

        if not user or not check_password_hash(user.password, password):
            flash("Invalid username or password.", "danger")
            return redirect(url_for("auth.login"))

        if user.is_blacklisted:
            flash("Your account has been restricted by the administrator.", "danger")
            return redirect(url_for("auth.login"))

        if user.role != "Admin" and not user.is_approved:
            flash("Your account is currently awaiting Admin verification.", "warning")
            return redirect(url_for("auth.login"))

        login_user(user)
        return redirect_dashboard(user.role)

    return render_template("login.html")

def redirect_dashboard(role):
    """Helper function to clean up role-based routing"""
    if role == "Admin":
        return redirect(url_for("admin.dashboard"))
    elif role == "Student":
        return redirect(url_for("student.dashboard"))
    elif role == "Company":
        return redirect(url_for("company.dashboard"))
    return redirect(url_for("auth.login"))

@auth.route("/logout")
@login_required
def logout():
    logout_user()
    session.clear() 
    flash("Successfully logged out.", "success")
    return redirect(url_for("auth.login"))