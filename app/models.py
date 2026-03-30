from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(db.Model, UserMixin):
    __tablename__ = "portal_users"
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)

    
    role = db.Column(db.String(15), nullable=False, info={'choices': ['Admin', 'Student', 'Company']})
    
    is_approved = db.Column(db.Boolean, default=False)
    is_blacklisted = db.Column(db.Boolean, default=False)

    student_profile = db.relationship(
        "StudentProfile",
        backref="account",
        uselist=False,
        cascade="all, delete-orphan")
    company_profile = db.relationship(
        "CompanyProfile",
        backref="account",
        uselist=False,
        cascade="all, delete-orphan")

    applications = db.relationship(
        "JobApplication",
        backref="applicant",
        lazy="dynamic",
        cascade="all, delete-orphan")
    managed_drives = db.relationship(
        "Drive",
        backref="recruiter",
        lazy=True,
        cascade="all, delete-orphan")

class StudentProfile(db.Model):
    __tablename__ = "student_details"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("portal_users.id"), nullable=False)
    register_number = db.Column(db.String(20), unique=True, nullable=False)

    resume_path = db.Column(db.String(255), nullable=True)

    full_name = db.Column(db.String(120))
    department = db.Column(db.String(80))
    cgpa = db.Column(db.Float)
    ssc_percent = db.Column(db.Float)
    hsc_percent = db.Column(db.Float)
    graduation_year = db.Column(db.Integer)
    skills = db.Column(db.Text)

    phone =db.Column(db.String(12), nullable=True)

class CompanyProfile(db.Model):
    __tablename__ = "company_details"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("portal_users.id"), nullable=False)
    
    company_name = db.Column(db.String(150), nullable=False)
    industry_type = db.Column(db.String(100))
    corporate_website = db.Column(db.String(200))
    hr_contact_email = db.Column(db.String(120))
    headquarters = db.Column(db.Text)

class Drive(db.Model):
    __tablename__ = "recruitment_drives"
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("portal_users.id"), nullable=False)
    
    job_title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    criteria = db.Column(db.Text, nullable=False)
    ctc_package = db.Column(db.Float, default=0.0)
    status = db.Column(db.String(15), nullable=False, default="Pending") 
    deadline = db.Column(db.DateTime)

    submissions = db.relationship("JobApplication", backref="target_drive", lazy=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class JobApplication(db.Model):
    __tablename__ = "application_records"
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("portal_users.id"), nullable=False)
    drive_id = db.Column(db.Integer, db.ForeignKey("recruitment_drives.id"), nullable=False)
    
    applied_on = db.Column(db.DateTime, default=datetime.utcnow)
    stage = db.Column(db.String(30), default="Applied") 

    __table_args__ = (db.UniqueConstraint("student_id", "drive_id", name="_student_drive_uc"),)






class PlacementRecord(db.Model):
    __tablename__ = 'placement_records'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('portal_users.id'), nullable=False)
    drive_id = db.Column(db.Integer, db.ForeignKey('recruitment_drives.id'), nullable=True)
    
    company_name = db.Column(db.String(100), nullable=False)
    package_lpa = db.Column(db.Float, default=0.0)
    placed_at = db.Column(db.DateTime, default=datetime.utcnow)

    student = db.relationship('User', backref='placements')
    drive = db.relationship('Drive', backref='placed_students')