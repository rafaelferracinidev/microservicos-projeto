import os
import requests
from flask import request
from flask_restful import Resource
from marshmallow import Schema, fields, validate

from app.database import db
from ..models import Reserva


GERENCIAMENTO_URL = os.environ.get('GERENCIAMENTO_URL', 'http://localhost:5000')


class ReservaSchema(Schema):
    id = fields.Int(dump_only=True)
    turma_id = fields.Int(required=True, validate=validate.Range(min=1))
    descricao = fields.Str(required=True)
    data_reserva = fields.Date(required=True, format='%Y-%m-%d')

reserva_schema = ReservaSchema()
reservas_schema = ReservaSchema(many=True)

class ReservaController(Resource):

    def post(self):
        
        dados = request.get_json()
        erros = reserva_schema.validate(dados)
        if erros:
            return erros, 400
        dados = reserva_schema.load(dados)  # converte data_reserva para date

        turma_id = dados['turma_id']
        url_turma = f"{GERENCIAMENTO_URL}/api/turmas/{turma_id}"
        
        try:
            response = requests.get(url_turma, timeout=5)
        except requests.exceptions.ConnectionError:
            return {"mensagem": "Serviço de Gerenciamento indisponível (503)."}, 503

        if response.status_code == 404:
            return {"mensagem": f"Turma com ID {turma_id} não existe no Gerenciamento."}, 404
        
        try:
            nova_reserva = Reserva(**dados)
            db.session.add(nova_reserva)
            db.session.commit()
            return reserva_schema.dump(nova_reserva), 201
        except Exception as e:
            db.session.rollback()
            return {"mensagem": f"Erro ao salvar a reserva: {str(e)}"}, 500
    
    def get(self, reserva_id=None):
        
        if reserva_id:
            reserva = Reserva.query.get(reserva_id)
            if not reserva:
                return {"mensagem": "Reserva não encontrada"}, 404
            return reserva_schema.dump(reserva)
        
        reservas = Reserva.query.all()
        return reservas_schema.dump(reservas)

    def put(self, reserva_id):
        """Atualiza uma reserva existente. Revalida o turma_id, se alterado."""
        reserva = Reserva.query.get(reserva_id)
        if not reserva:
            return {"mensagem": "Reserva não encontrada para atualização."}, 404

        dados = request.get_json()
       
        erros = reserva_schema.validate(dados, partial=True)
        if erros:
            return erros, 400
        dados = reserva_schema.load(dados, partial=True)

        
        if 'turma_id' in dados and dados['turma_id'] != reserva.turma_id:
            novo_turma_id = dados['turma_id']
            url_turma = f"{GERENCIAMENTO_URL}/api/turmas/{novo_turma_id}"
            
            
            try:
                response = requests.get(url_turma, timeout=5)
            except requests.exceptions.ConnectionError:
                return {"mensagem": "Serviço de Gerenciamento indisponível (503)."}, 503

            if response.status_code == 404:
                return {"mensagem": f"Novo Turma ID {novo_turma_id} não existe no Gerenciamento."}, 404
            
       
        try:
            for chave, valor in dados.items():
                setattr(reserva, chave, valor)
            
            db.session.commit()
            return reserva_schema.dump(reserva), 200
        except Exception as e:
            db.session.rollback()
            return {"mensagem": f"Erro ao atualizar a reserva: {str(e)}"}, 500

    def delete(self, reserva_id):
        """Exclui uma reserva."""
        reserva = Reserva.query.get(reserva_id)
        if not reserva:
          
            return {"mensagem": "Reserva não encontrada para exclusão."}, 404 
        
        try:
            db.session.delete(reserva)
            db.session.commit()
            
            return "", 204 
        except Exception as e:
            db.session.rollback()
            return {"mensagem": f"Erro ao excluir a reserva: {str(e)}"}, 500