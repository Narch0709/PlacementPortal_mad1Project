from flask import Flask
from flask_login import LoginManager
from app.models import db
import os


def create_app():
    app = Flask(__name__)

    app.config["SECRET_KEY"] = os.environ.get(
        "SECRET_KEY",
        "dev_secret_key_change_in_production"
    )

    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///placement.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    login_manager = LoginManager()
    login_manager.login_view = "auth.login"
    login_manager.init_app(app)

    from app.models import User

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

   
    from app.routes.auth import auth
    from app.routes.admin import admin
    from app.routes.company import company
    from app.routes.student import student

    app.register_blueprint(auth)
    app.register_blueprint(admin, url_prefix="/admin")
    app.register_blueprint(company, url_prefix="/company")
    app.register_blueprint(student, url_prefix="/student")

    return app