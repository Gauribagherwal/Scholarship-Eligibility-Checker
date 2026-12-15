# app/__init__.py
# Creates and configures the Flask application.

from flask import Flask

from config import Config
from app import db
from app.utils.csrf import generate_csrf_token, protect_csrf


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Make sure the database is closed after every request
    db.init_app(app)

    # CSRF protection: check every POST request, and let templates use csrf_token()
    app.before_request(protect_csrf)
    app.jinja_env.globals["csrf_token"] = generate_csrf_token

    # Register modules (blueprints)
    from app.main import main_bp
    from app.auth import auth_bp
    from app.dashboard import dashboard_bp
    from app.student import student_bp
    from app.scholarships import scholarships_bp
    from app.eligibility import eligibility_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(scholarships_bp)
    app.register_blueprint(eligibility_bp)

    return app