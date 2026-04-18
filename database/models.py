from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Analysis(db.Model):
    id         = db.Column(db.Integer,  primary_key=True)
    code       = db.Column(db.Text,     nullable=False)
    total_bugs = db.Column(db.Integer,  default=0)
    errors     = db.Column(db.Integer,  default=0)
    warnings   = db.Column(db.Integer,  default=0)
    score      = db.Column(db.Integer,  default=100)
    grade      = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)