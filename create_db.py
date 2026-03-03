from app import create_app
from app.models import db, User
from werkzeug.security import generate_password_hash


def initialize_database():
    app = create_app()

    with app.app_context():
        db.drop_all()
        db.create_all()

        default_admin_username = "admin_cell"
        default_admin_password = "admin123"

        existing_admin = User.query.filter_by(
            username=default_admin_username
        ).first()

        if not existing_admin:
            admin_user = User(
                username=default_admin_username,
                password=generate_password_hash(default_admin_password),
                role="Admin",
                is_approved=True,
                is_blacklisted=False
            )

            db.session.add(admin_user)
            db.session.commit()

            print("Database initialized with default admin account.")
        else:
            print("Admin account already exists.")


if __name__ == "__main__":
    initialize_database()