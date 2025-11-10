from flask import Flask
from flask_restful import Api
from app.database import config_db
from app.controllers.atividades import AtividadeController 
from flasgger import Swagger

def create_app():
    app = Flask(__name__)
    db = config_db(app) 

    app.config['SWAGGER'] = {
        'title': 'API - Serviço de Atividades', 
        'uiversion': 3
    }
    Swagger(app) 

    api = Api(app, prefix='/api')

    api.add_resource(AtividadeController, '/atividades', '/atividades/<int:atividade_id>')
    
    with app.app_context():
        db.create_all() 

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5002)