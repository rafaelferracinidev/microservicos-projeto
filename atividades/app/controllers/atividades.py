import os
import requests
from flask import jsonify, request
from flask_restful import Resource
from marshmallow import Schema, fields, validate

from app.database import db
from ..models import Atividade

# URL de integração
GERENCIAMENTO_URL = os.environ.get('GERENCIAMENTO_URL', 'http://localhost:5000')

class AtividadeSchema(Schema):
    id = fields.Int(dump_only=True)
    turma_id = fields.Int(required=True, validate=validate.Range(min=1))
    professor_id = fields.Int(required=True, validate=validate.Range(min=1))
    descricao = fields.Str(required=True)
    nota = fields.Float(required=False)

atividade_schema = AtividadeSchema()
atividades_schema = AtividadeSchema(many=True)

# Função auxiliar para validar IDs no Gerenciamento
def validar_id_externo(entity_name, entity_id):
    url = f"{GERENCIAMENTO_URL}/api/{entity_name}/{entity_id}"
    try:
        response = requests.get(url, timeout=5)
    except requests.exceptions.ConnectionError:
        return False, {"mensagem": "Serviço de Gerenciamento indisponível (503)."}, 503
    
    if response.status_code == 404:
        return False, {"mensagem": f"{entity_name.capitalize()} com ID {entity_id} não existe."}, 404
    
    return True, None, 200


class AtividadeController(Resource):

    def post(self):
        dados = request.get_json()
        erros = atividade_schema.validate(dados)
        if erros:
            return erros, 400

        valido, erro_msg, status_code = validar_id_externo('professores', dados['professor_id'])
        if not valido:
            return jsonify(erro_msg), status_code
        
        valido, erro_msg, status_code = validar_id_externo('turmas', dados['turma_id'])
        if not valido:
            return jsonify(erro_msg), status_code
        
        try:
            nova_atividade = Atividade(**dados)
            db.session.add(nova_atividade)
            db.session.commit()
            return atividade_schema.dump(nova_atividade), 201
        except Exception as e:
            db.session.rollback()
            return jsonify({"mensagem": f"Erro ao salvar a atividade: {str(e)}"}, 500)

    def get(self, atividade_id=None):
        if atividade_id:
            atividade = Atividade.query.get(atividade_id)
            if not atividade:
                return {"mensagem": "Atividade não encontrada"}, 404
            return atividade_schema.dump(atividade)
        
        atividades = Atividade.query.all()
        return atividades_schema.dump(atividades)
    
    def put(self, atividade_id):
        atividade = Atividade.query.get(atividade_id)
        if not atividade:
            return {"mensagem": "Atividade não encontrada para atualização."}, 404

        dados = request.get_json()
        erros = atividade_schema.validate(dados, partial=True)
        if erros:
            return erros, 400

        if 'professor_id' in dados and dados['professor_id'] != atividade.professor_id:
            valido, erro_msg, status_code = validar_id_externo('professores', dados['professor_id'])
            if not valido:
                return jsonify(erro_msg), status_code
            
        if 'turma_id' in dados and dados['turma_id'] != atividade.turma_id:
            valido, erro_msg, status_code = validar_id_externo('turmas', dados['turma_id'])
            if not valido:
                return jsonify(erro_msg), status_code

        try:
            for chave, valor in dados.items():
                setattr(atividade, chave, valor)
            
            db.session.commit()
            return atividade_schema.dump(atividade), 200
        except Exception as e:
            db.session.rollback()
            return jsonify({"mensagem": f"Erro ao atualizar a atividade: {str(e)}"}, 500)

    def delete(self, atividade_id):
        atividade = Atividade.query.get(atividade_id)
        if not atividade:
            return {"mensagem": "Atividade não encontrada para exclusão."}, 404 
        
        try:
            db.session.delete(atividade)
            db.session.commit()
            return "", 204 
        except Exception as e:
            db.session.rollback()
            return jsonify({"mensagem": f"Erro ao excluir a atividade: {str(e)}"}, 500)