from flasgger import Swagger
from flask import Flask

from app.config import DevelopmentConfig
from app.extensions import ma, migrate
from app.rotadoprojeto import register_routes
from database import db


def create_app(config_object=DevelopmentConfig):
    """Application factory do serviço de gerenciamento."""
    app = Flask(__name__)
    app.config.from_object(config_object)
    app.config["SWAGGER"] = {"title": "API - Gerenciamento Escolar", "uiversion": 3}

    db.init_app(app)
    migrate.init_app(app, db)
    ma.init_app(app)
    Swagger(app)

    register_routes(app)

    with app.app_context():
        from app import models  # noqa: F401

        db.create_all()

    return app
