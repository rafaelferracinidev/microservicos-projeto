from .database import db
from sqlalchemy import Float

class Atividade(db.Model):
    __tablename__ = 'atividades'
    id = db.Column(db.Integer, primary_key=True)
    
    turma_id = db.Column(db.Integer, nullable=False) 
    professor_id = db.Column(db.Integer, nullable=False)
    
    descricao = db.Column(db.String(128), nullable=False)
    nota = db.Column(Float, nullable=True) 
    
    def __repr__(self):
        return f'<Atividade {self.id} - Turma {self.turma_id}>'