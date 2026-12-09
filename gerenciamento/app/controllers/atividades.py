from flask import Blueprint, jsonify, request
from database import db
from app.models import Atividade
from datetime import datetime

bp = Blueprint('atividades', __name__, url_prefix='/api/atividades')

@bp.route('/', methods=['GET'])
def get_atividades():
    atividades = Atividade.query.all()
    return jsonify([a.to_dict() for a in atividades])

@bp.route('/<int:atividade_id>', methods=['GET'])
def get_atividade(atividade_id):
    atividade = Atividade.query.get_or_404(atividade_id)
    return jsonify(atividade.to_dict())

@bp.route('/', methods=['POST'])
def create_atividade():
    data = request.get_json()
    data_entrega = None
    if 'data_entrega' in data and data['data_entrega']:
        data_entrega = datetime.strptime(data['data_entrega'], '%Y-%m-%d').date()

    new_atividade = Atividade(
        nome_atividade=data['nome_atividade'],
        descricao=data.get('descricao'),
        peso_porcento=data.get('peso_porcento'),
        data_entrega=data_entrega,
        turma_id=data['turma_id'],
        professor_id=data['professor_id']
    )
    db.session.add(new_atividade)
    db.session.commit()
    return jsonify(new_atividade.to_dict()), 201

@bp.route('/<int:atividade_id>', methods=['PUT'])
def update_atividade(atividade_id):
    atividade = Atividade.query.get_or_404(atividade_id)
    data = request.get_json()

    atividade.nome_atividade = data.get('nome_atividade', atividade.nome_atividade)
    atividade.descricao = data.get('descricao', atividade.descricao)
    atividade.peso_porcento = data.get('peso_porcento', atividade.peso_porcento)
    if 'data_entrega' in data and data['data_entrega']:
        atividade.data_entrega = datetime.strptime(data['data_entrega'], '%Y-%m-%d').date()
    atividade.turma_id = data.get('turma_id', atividade.turma_id)
    atividade.professor_id = data.get('professor_id', atividade.professor_id)

    db.session.commit()
    return jsonify(atividade.to_dict())

@bp.route('/<int:atividade_id>', methods=['DELETE'])
def delete_atividade(atividade_id):
    atividade = Atividade.query.get_or_404(atividade_id)
    db.session.delete(atividade)
    db.session.commit()
    return jsonify({'message': 'Atividade deletada com sucesso'}), 204