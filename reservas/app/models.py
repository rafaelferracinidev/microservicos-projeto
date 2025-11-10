from .database import db
from sqlalchemy import Date

class Reserva(db.Model):
    __tablename__ = 'reservas'
    id = db.Column(db.Integer, primary_key=True)
    
    turma_id = db.Column(db.Integer, nullable=False) 
    
    descricao = db.Column(db.String(128), nullable=False)
    data_reserva = db.Column(Date, nullable=False)
    
    def __repr__(self):
        return f'<Reserva {self.id} - Turma {self.turma_id}>'