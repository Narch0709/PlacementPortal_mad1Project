Campus Placement Portal - README

Python: 3.10+ recommended

Quick Run Steps (Windows PowerShell)

1) Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

2) Create database 
python create_db.py

3) Run the application
python run.py

4) Open in browser
http://127.0.0.1:5000 

5) Admin credentials
username : admin_cell
password : admin123


Project Overview
The Campus Placement Portal is a role-based web application developed using Flask. 
It allows Admin, Companies, and Students to manage placement drives and applications within an institute.

Roles
Admin
- Approve companies
- Approve placement drives
- View students and applications
- Blacklist users

Company
- Create company profile
- Create placement drives
- View student applications
- Shortlist/select candidates

Student
- Register and login
- Update academic profile
- Upload resume
- Apply for placement drives
- Track application status


Technologies Used
- Python
- Flask
- SQLAlchemy
- SQLite
- Jinja2
- Bootstrap


Project Structure

app/
    routes/
        admin.py
        auth.py
        company.py
        student.py

    templates/
    static/
    models.py
    __init__.py

instance/
    placement.db

run.py
create_db.py
requirements.txt