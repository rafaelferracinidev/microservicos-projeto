import os

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

def config_db(app):
    """Configura e inicializa o banco de dados para o microsserviço."""
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///data.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db.init_app(app)
    return db