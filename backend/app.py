from __future__ import annotations

from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager

from .config import settings
from .database import db
from .models import bcrypt
from .routes.auth_routes import auth_bp
from .routes.company_routes import company_bp
from .routes.issue_routes import issues_bp
from .routes.mail_routes import mail_bp


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = settings.secret_key
    app.config["SQLALCHEMY_DATABASE_URI"] = settings.database_url
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["JWT_SECRET_KEY"] = settings.jwt_secret_key

    CORS(app, resources={r"/api/*": {"origins": "*"}})

    db.init_app(app)
    bcrypt.init_app(app)
    JWTManager(app)

    with app.app_context():
        db.create_all()

    app.register_blueprint(auth_bp)
    app.register_blueprint(company_bp)
    app.register_blueprint(issues_bp)
    app.register_blueprint(mail_bp)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app


app = create_app()

