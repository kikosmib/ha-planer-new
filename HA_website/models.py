from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(200))  # gespeichert als Klartext (für dein Projekt)

    def set_password(self, password):
        self.password = password  # ❗ KEIN HASH mehr

    def check_password(self, password):
        return self.password == password
    
is_banned = db.Column(db.Boolean, default=False)

class Homework(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    subject = db.Column(db.String(100))
    task = db.Column(db.String(300))
    deadline = db.Column(db.String(50))  # NEU
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
