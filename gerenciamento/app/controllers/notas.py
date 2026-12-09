from flask import Blueprint, jsonify, request
from database import db
from app.models import Nota

bp = Blueprint('notas', __name__, url_prefix='/api/notas')

@bp.route('/', methods=['GET'])
def get_notas():
    notas = Nota.query.all()
    return jsonify([n.to_dict() for n in notas])

@bp.route('/<int:nota_id>', methods=['GET'])
def get_nota(nota_id):
    nota = Nota.query.get_or_404(nota_id)
    return jsonify(nota.to_dict())

@bp.route('/', methods=['POST'])
def create_nota():
    data = request.get_json()
    new_nota = Nota(
        nota=data['nota'],
        aluno_id=data['aluno_id'],
        atividade_id=data['atividade_id']
    )
    db.session.add(new_nota)
    db.session.commit()
    return jsonify(new_nota.to_dict()), 201

@bp.route('/<int:nota_id>', methods=['PUT'])
def update_nota(nota_id):
    nota = Nota.query.get_or_404(nota_id)
    data = request.get_json()
    nota.nota = data.get('nota', nota.nota)
    nota.aluno_id = data.get('aluno_id', nota.aluno_id)
    nota.atividade_id = data.get('atividade_id', nota.atividade_id)
    db.session.commit()
    return jsonify(nota.to_dict())

@bp.route('/<int:nota_id>', methods=['DELETE'])
def delete_nota(nota_id):
    nota = Nota.query.get_or_404(nota_id)
    db.session.delete(nota)
    db.session.commit()
    return jsonify({'message': 'Nota deletada com sucesso'}), 204