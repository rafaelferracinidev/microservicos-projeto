from flask import request, jsonify
from sqlalchemy import inspect, text
from flasgger import swag_from
from database import db
from app.models import Aluno, Professor, Turma, Reserva, Atividade, Nota
from datetime import datetime


def register_crud_routes(app):

    # ------------------- ALUNO -------------------
    @app.route('/aluno', methods=['POST'])
    @swag_from({
        'tags': ['Aluno'],
        'summary': 'Cria um novo aluno',
        'description': 'Adiciona um novo aluno ao banco de dados.',
        'parameters': [{
            'name': 'body',
            'in': 'body',
            'required': True,
            'schema': {
                'type': 'object',
                'properties': {
                    'nome': {'type': 'string'},
                    'idade': {'type': 'integer'},
                    'turma_id': {'type': 'integer'},
                    'data_nascimento': {'type': 'string', 'format': 'date'},
                    'semestre': {'type': 'string'},
                    'nota_semestre': {'type': 'number'},
                    'media_final': {'type': 'number'}
                },
                'required': ['nome', 'idade', 'turma_id', 'data_nascimento']
            }
        }],
        'responses': {
            201: {'description': 'Aluno criado com sucesso'},
            400: {'description': 'Erro de validação'}
        }
    })
    def create_aluno():
        data = request.get_json()
        try:
            data_nasc = datetime.strptime(data['data_nascimento'], '%Y-%m-%d').date()
        except Exception:
            return jsonify({"error": "data_nascimento inválida. Use o formato YYYY-MM-DD"}), 400

        aluno = Aluno(
            nome=data['nome'],
            idade=data['idade'],
            turma_id=data['turma_id'],
            data_nascimento=data_nasc,
            semestre=data.get('semestre'),
            nota_semestre=data.get('nota_semestre'),
            media_final=data.get('media_final')
        )
        db.session.add(aluno)
        db.session.commit()
        return jsonify(aluno.to_dict()), 201

    @app.route('/aluno', methods=['GET'])
    @swag_from({
        'tags': ['Aluno'],
        'summary': 'Lista todos os alunos',
        'description': 'Retorna uma lista com todos os alunos cadastrados.',
        'responses': {200: {'description': 'Lista de alunos'}}
    })
    def get_alunos():
        alunos = Aluno.query.all()
        return jsonify([a.to_dict() for a in alunos])

    @app.route('/aluno/<int:aluno_id>', methods=['PUT'])
    @swag_from({
        'tags': ['Aluno'],
        'summary': 'Atualiza um aluno existente',
        'parameters': [{
            'name': 'aluno_id',
            'in': 'path',
            'required': True,
            'type': 'integer'
        }],
        'responses': {200: {'description': 'Aluno atualizado com sucesso'}}
    })
    def update_aluno(aluno_id):
        data = request.get_json()
        aluno = Aluno.query.get_or_404(aluno_id)

        if 'data_nascimento' in data:
            try:
                aluno.data_nascimento = datetime.strptime(data['data_nascimento'], '%Y-%m-%d').date()
            except Exception:
                return jsonify({"error": "data_nascimento inválida"}), 400

        for campo in ['nome', 'idade', 'turma_id', 'semestre', 'nota_semestre', 'media_final']:
            if campo in data:
                setattr(aluno, campo, data[campo])

        db.session.commit()
        return jsonify(aluno.to_dict())

    @app.route('/aluno/<int:aluno_id>', methods=['DELETE'])
    @swag_from({
        'tags': ['Aluno'],
        'summary': 'Deleta um aluno',
        'parameters': [{'name': 'aluno_id', 'in': 'path', 'required': True, 'type': 'integer'}],
        'responses': {200: {'description': 'Aluno deletado com sucesso'}}
    })
    def delete_aluno(aluno_id):
        aluno = Aluno.query.get_or_404(aluno_id)
        db.session.delete(aluno)
        db.session.commit()
        return jsonify({'message': 'Aluno deletado com sucesso'}), 200


    # ------------------- PROFESSOR -------------------
    @app.route('/professor', methods=['POST'])
    @swag_from({
        'tags': ['Professor'],
        'summary': 'Cria um novo professor',
        'parameters': [{
            'name': 'body',
            'in': 'body',
            'required': True,
            'schema': {
                'type': 'object',
                'properties': {
                    'nome': {'type': 'string'},
                    'idade': {'type': 'integer'},
                    'materia': {'type': 'string'},
                    'observacoes': {'type': 'string'}
                },
                'required': ['nome', 'idade', 'materia']
            }
        }],
        'responses': {201: {'description': 'Professor criado com sucesso'}}
    })
    def create_professor():
        data = request.get_json()
        prof = Professor(
            nome=data['nome'],
            idade=data['idade'],
            materia=data['materia'],
            observacoes=data.get('observacoes')
        )
        db.session.add(prof)
        db.session.commit()
        return jsonify(prof.to_dict()), 201

    @app.route('/professor', methods=['GET'])
    @swag_from({
        'tags': ['Professor'],
        'summary': 'Lista todos os professores',
        'responses': {200: {'description': 'Lista de professores'}}
    })
    def get_professores():
        professores = Professor.query.all()
        return jsonify([p.to_dict() for p in professores])

    @app.route('/professor/<int:prof_id>', methods=['PUT'])
    @swag_from({
        'tags': ['Professor'],
        'summary': 'Atualiza um professor existente',
        'parameters': [{'name': 'prof_id', 'in': 'path', 'required': True, 'type': 'integer'}],
        'responses': {200: {'description': 'Professor atualizado com sucesso'}}
    })
    def update_professor(prof_id):
        data = request.get_json()
        prof = Professor.query.get_or_404(prof_id)
        for campo in ['nome', 'idade', 'materia', 'observacoes']:
            if campo in data:
                setattr(prof, campo, data[campo])
        db.session.commit()
        return jsonify(prof.to_dict())

    @app.route('/professor/<int:prof_id>', methods=['DELETE'])
    @swag_from({
        'tags': ['Professor'],
        'summary': 'Deleta um professor',
        'parameters': [{'name': 'prof_id', 'in': 'path', 'required': True, 'type': 'integer'}],
        'responses': {200: {'description': 'Professor deletado com sucesso'}}
    })
    def delete_professor(prof_id):
        prof = Professor.query.get_or_404(prof_id)
        db.session.delete(prof)
        db.session.commit()
        return jsonify({'message': 'Professor deletado com sucesso'}), 200


# ------------------- TURMA -------------------
    @app.route('/turma', methods=['POST'])
    @swag_from({
        'tags': ['Turma'],
        'summary': 'Cria uma nova turma',
        'parameters': [{
            'name': 'body',
            'in': 'body',
            'required': True,
            'schema': {
                'type': 'object',
                'properties': {
                    'descricao': {'type': 'string'},
                    'professor_id': {'type': 'integer'},
                    'ativo': {'type': 'boolean'}
                },
                'required': ['descricao', 'professor_id']
            }
        }],
        'responses': {201: {'description': 'Turma criada com sucesso'}}
    })
    def create_turma():
        data = request.get_json()
        turma_nova = Turma(
            descricao=data.get('descricao'),
            professor_id=data.get('professor_id'),
            ativo=data.get('ativo', True)
        )
        db.session.add(turma_nova)
        db.session.commit()
        return jsonify({"message": "Turma criada", "id": turma_nova.id}), 201

    @app.route('/turma', methods=['GET'])
    @swag_from({
        'tags': ['Turma'],
        'summary': 'Lista todas as turmas',
        'responses': {200: {'description': 'Lista de turmas'}}
    })
    def get_turmas():
        turmas = Turma.query.all()
        return jsonify([t.to_dict() for t in turmas])

    @app.route('/turma/<int:turma_id>', methods=['PUT'])
    @swag_from({
        'tags': ['Turma'],
        'summary': 'Atualiza uma turma existente',
        'parameters': [
            {'name': 'turma_id', 'in': 'path', 'type': 'integer', 'required': True},
            {'name': 'body', 'in': 'body', 'schema': {
                'type': 'object',
                'properties': {
                    'descricao': {'type': 'string'},
                    'professor_id': {'type': 'integer'},
                    'ativo': {'type': 'boolean'}
                }
            }}
        ],
        'responses': {200: {'description': 'Turma atualizada com sucesso'}}
    })
    def update_turma(turma_id):
        data = request.get_json()
        turma = Turma.query.get_or_404(turma_id)
        turma.descricao = data.get('descricao', turma.descricao)
        turma.professor_id = data.get('professor_id', turma.professor_id)
        turma.ativo = data.get('ativo', turma.ativo)
        db.session.commit()
        return jsonify({"message": "Turma atualizada"})

    @app.route('/turma/<int:turma_id>', methods=['DELETE'])
    @swag_from({
        'tags': ['Turma'],
        'summary': 'Deleta uma turma',
        'parameters': [{'name': 'turma_id', 'in': 'path', 'type': 'integer', 'required': True}],
        'responses': {200: {'description': 'Turma deletada com sucesso'}}
    })
    def delete_turma(turma_id):
        turma = Turma.query.get_or_404(turma_id)
        db.session.delete(turma)
        db.session.commit()
        return jsonify({"message": "Turma deletada"})


    # ------------------- RESERVA -------------------
    @app.route('/reserva', methods=['POST'])
    @swag_from({
        'tags': ['Reserva'],
        'summary': 'Cria uma nova reserva',
        'responses': {201: {'description': 'Reserva criada com sucesso'}}
    })
    def create_reserva():
        data = request.get_json()
        data_reserva = None
        if 'data' in data and data['data']:
            data_reserva = datetime.strptime(data['data'], '%Y-%m-%d').date()

        reserva = Reserva(
            num_sala=data['num_sala'],
            lab=data.get('lab', False),
            data=data_reserva,
            turma_id=data['turma_id']
        )
        db.session.add(reserva)
        db.session.commit()
        return jsonify(reserva.to_dict()), 201

    @app.route('/reserva', methods=['GET'])
    @swag_from({
        'tags': ['Reserva'],
        'summary': 'Lista todas as reservas',
        'responses': {200: {'description': 'Lista de reservas'}}
    })
    def get_reservas():
        reservas = Reserva.query.all()
        return jsonify([r.to_dict() for r in reservas])

    @app.route('/reserva/<int:reserva_id>', methods=['PUT'])
    @swag_from({
        'tags': ['Reserva'],
        'summary': 'Atualiza uma reserva existente',
        'parameters': [{'name': 'reserva_id', 'in': 'path', 'required': True, 'type': 'integer'}],
        'responses': {200: {'description': 'Reserva atualizada com sucesso'}}
    })
    def update_reserva(reserva_id):
        data = request.get_json()
        reserva = Reserva.query.get_or_404(reserva_id)
        for campo in ['num_sala', 'lab', 'turma_id']:
            if campo in data:
                setattr(reserva, campo, data[campo])
        if 'data' in data and data['data']:
            reserva.data = datetime.strptime(data['data'], '%Y-%m-%d').date()
        db.session.commit()
        return jsonify(reserva.to_dict())

    @app.route('/reserva/<int:reserva_id>', methods=['DELETE'])
    @swag_from({
        'tags': ['Reserva'],
        'summary': 'Deleta uma reserva',
        'parameters': [{'name': 'reserva_id', 'in': 'path', 'required': True, 'type': 'integer'}],
        'responses': {200: {'description': 'Reserva deletada com sucesso'}}
    })
    def delete_reserva(reserva_id):
        reserva = Reserva.query.get_or_404(reserva_id)
        db.session.delete(reserva)
        db.session.commit()
        return jsonify({'message': 'Reserva deletada com sucesso'}), 200


    # ------------------- ATIVIDADE -------------------
    @app.route('/atividade', methods=['POST'])
    @swag_from({
        'tags': ['Atividade'],
        'summary': 'Cria uma nova atividade',
        'responses': {201: {'description': 'Atividade criada com sucesso'}}
    })
    def create_atividade():
        data = request.get_json()
        data_entrega = None
        if 'data_entrega' in data and data['data_entrega']:
            data_entrega = datetime.strptime(data['data_entrega'], '%Y-%m-%d').date()

        atividade = Atividade(
            nome_atividade=data['nome_atividade'],
            descricao=data.get('descricao'),
            peso_porcento=data.get('peso_porcento'),
            data_entrega=data_entrega,
            turma_id=data['turma_id'],
            professor_id=data['professor_id']
        )
        db.session.add(atividade)
        db.session.commit()
        return jsonify(atividade.to_dict()), 201

    @app.route('/atividade', methods=['GET'])
    @swag_from({
        'tags': ['Atividade'],
        'summary': 'Lista todas as atividades',
        'responses': {200: {'description': 'Lista de atividades'}}
    })
    def get_atividades():
        atividades = Atividade.query.all()
        return jsonify([a.to_dict() for a in atividades])

    @app.route('/atividade/<int:atividade_id>', methods=['PUT'])
    @swag_from({
        'tags': ['Atividade'],
        'summary': 'Atualiza uma atividade existente',
        'parameters': [{'name': 'atividade_id', 'in': 'path', 'required': True, 'type': 'integer'}],
        'responses': {200: {'description': 'Atividade atualizada com sucesso'}}
    })
    def update_atividade(atividade_id):
        data = request.get_json()
        atividade = Atividade.query.get_or_404(atividade_id)
        for campo in ['nome_atividade', 'descricao', 'peso_porcento', 'turma_id', 'professor_id']:
            if campo in data:
                setattr(atividade, campo, data[campo])
        if 'data_entrega' in data and data['data_entrega']:
            atividade.data_entrega = datetime.strptime(data['data_entrega'], '%Y-%m-%d').date()
        db.session.commit()
        return jsonify(atividade.to_dict())

    @app.route('/atividade/<int:atividade_id>', methods=['DELETE'])
    @swag_from({
        'tags': ['Atividade'],
        'summary': 'Deleta uma atividade',
        'parameters': [{'name': 'atividade_id', 'in': 'path', 'required': True, 'type': 'integer'}],
        'responses': {200: {'description': 'Atividade deletada com sucesso'}}
    })
    def delete_atividade(atividade_id):
        atividade = Atividade.query.get_or_404(atividade_id)
        db.session.delete(atividade)
        db.session.commit()
        return jsonify({'message': 'Atividade deletada com sucesso'}), 200


    # ------------------- NOTA -------------------
    @app.route('/nota', methods=['POST'])
    @swag_from({
        'tags': ['Nota'],
        'summary': 'Cria uma nova nota',
        'responses': {201: {'description': 'Nota criada com sucesso'}}
    })
    def create_nota():
        data = request.get_json()
        nota = Nota(
            nota=data['nota'],
            aluno_id=data['aluno_id'],
            atividade_id=data['atividade_id']
        )
        db.session.add(nota)
        db.session.commit()
        return jsonify(nota.to_dict()), 201

    @app.route('/nota', methods=['GET'])
    @swag_from({
        'tags': ['Nota'],
        'summary': 'Lista todas as notas',
        'responses': {200: {'description': 'Lista de notas'}}
    })
    def get_notas():
        notas = Nota.query.all()
        return jsonify([n.to_dict() for n in notas])

    @app.route('/nota/<int:nota_id>', methods=['PUT'])
    @swag_from({
        'tags': ['Nota'],
        'summary': 'Atualiza uma nota existente',
        'parameters': [{'name': 'nota_id', 'in': 'path', 'required': True, 'type': 'integer'}],
        'responses': {200: {'description': 'Nota atualizada com sucesso'}}
    })
    def update_nota(nota_id):
        data = request.get_json()
        nota = Nota.query.get_or_404(nota_id)
        for campo in ['nota', 'aluno_id', 'atividade_id']:
            if campo in data:
                setattr(nota, campo, data[campo])
        db.session.commit()
        return jsonify(nota.to_dict())

    @app.route('/nota/<int:nota_id>', methods=['DELETE'])
    @swag_from({
        'tags': ['Nota'],
        'summary': 'Deleta uma nota',
        'parameters': [{'name': 'nota_id', 'in': 'path', 'required': True, 'type': 'integer'}],
        'responses': {200: {'description': 'Nota deletada com sucesso'}}
    })
    def delete_nota(nota_id):
        nota = Nota.query.get_or_404(nota_id)
        db.session.delete(nota)
        db.session.commit()
        return jsonify({'message': 'Nota deletada com sucesso'}), 200


    # ------------------- SHOW DB -------------------
    @app.route('/show-db', methods=['GET'])
    @swag_from({
        'tags': ['Banco'],
        'summary': 'Exibe todos os dados do banco de dados',
        'responses': {200: {'description': 'Conteúdo completo das tabelas'}}
    })
    def show_db():
        inspector = inspect(db.engine)
        all_data = {}
        for table_name in inspector.get_table_names():
            result = db.session.execute(text(f'SELECT * FROM {table_name}')).fetchall()
            cols = [c['name'] for c in inspector.get_columns(table_name)]
            all_data[table_name] = [dict(zip(cols, r)) for r in result]
        return jsonify(all_data)