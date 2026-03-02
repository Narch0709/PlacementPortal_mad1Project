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

        if not all([username, password, role, display_name]):
            flash("All fields are mandatory. Please fill in everything.", "danger")
            return redirect(url_for("auth.register"))

        if role not in ["Student", "Company"]:
            flash("Invalid role detected.", "danger")
            return redirect(url_for("auth.register"))

        if User.query.filter_by(username=username).first():
            flash("Username already taken. Try another one.", "warning")
            return redirect(url_for("auth.register"))

        if role == "Student":
            approval_status = True
        else:
            approval_status = False

        try:
            new_user = User(
                username=username,
                password=generate_password_hash(password),
                role=role,
                is_approved=approval_status
            )
            db.session.add(new_user)
            db.session.flush() 

            if role == "Student":
                new_profile = StudentProfile(user_id=new_user.id, full_name=display_name)
            else:
                new_profile = CompanyProfile(user_id=new_user.id, company_name=display_name)
            
            db.session.add(new_profile)
            db.session.commit()

            if role == "Company":
                flash("Registration successful! Your account is pending Admin approval.", "info")
            else:
                flash("Registration successful! You may log in now.", "success")
            
            return redirect(url_for("auth.login"))

        except Exception as e:
            db.session.rollback()
            flash("A system error occurred. Registration rolled back.", "danger")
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
