from . import db
from flask_login import UserMixin
from sqlalchemy.sql import func

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False) # Hashed
    name = db.Column(db.String(150), nullable=True) # Real Name
    role = db.Column(db.String(50), nullable=False) # 'admin' or 'panel'
    # For panels:
    program_id = db.Column(db.Integer, db.ForeignKey('program.id'), nullable=True)
    
    # Relationships
    scores = db.relationship('Score', backref='panel', lazy=True)

class Program(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False) # BSCS, BSIT...
    name = db.Column(db.String(150), nullable=False)
    
    teams = db.relationship('Team', backref='program', lazy=True)
    panel_users = db.relationship('User', backref='program', lazy=True)

class Team(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order = db.Column(db.Integer, default=0) # NEW: Presentation order number
    name = db.Column(db.String(150), nullable=False)
    program_id = db.Column(db.Integer, db.ForeignKey('program.id'), nullable=False)
    
    scores = db.relationship('Score', backref='team', lazy=True)

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    
    criteria = db.relationship('Criterion', backref='category', lazy=True)

class Criterion(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    max_score = db.Column(db.Integer, nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    
    scores = db.relationship('Score', backref='criterion', lazy=True)

class Score(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    score_value = db.Column(db.Integer, nullable=False)
    
    team_id = db.Column(db.Integer, db.ForeignKey('team.id'), nullable=False)
    criterion_id = db.Column(db.Integer, db.ForeignKey('criterion.id'), nullable=False)
    panel_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)