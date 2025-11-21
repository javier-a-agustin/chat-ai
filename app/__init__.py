import os
from flask import Flask
from .database import init_db
from . import routes


def create_app():
    # Get the parent directory (project root) for templates and static
    template_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "templates"))

    app = Flask(__name__, template_folder=template_dir)
    app.config["SECRET_KEY"] = "dev-secret-key"
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///chatroom.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # Initialize database
    init_db(app)

    # Register routes

    app.register_blueprint(routes.bp)

    return app
