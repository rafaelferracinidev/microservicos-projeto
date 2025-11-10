from database import db

class Atividade(db.Model):
    __tablename__ = "atividades"
    id = db.Column(db.Integer, primary_key=True)
    nome_atividade = db.Column(db.String(50), nullable=False)
    descricao = db.Column(db.String(100))
    peso_porcento = db.Column(db.Integer)
    data_entrega = db.Column(db.Date)
    turma_id = db.Column(db.Integer, db.ForeignKey('turma.id'), nullable=False)
    professor_id = db.Column(db.Integer, db.ForeignKey('professor.id'), nullable=False)
    
    notas = db.relationship('Nota', backref='atividade', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'nome_atividade': self.nome_atividade,
            'descricao': self.descricao,
            'peso_porcento': self.peso_porcento,
            'data_entrega': self.data_entrega.isoformat() if self.data_entrega else None,
            'turma_id': self.turma_id,
            'professor_id': self.professor_id
        }