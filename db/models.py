from . import db


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    login = db.Column(db.String(30), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)

    profile = db.relationship('Profile', backref='user', uselist=False, cascade='all, delete-orphan')


class Profile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, unique=True)
    name = db.Column(db.String(50), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    sex = db.Column(db.String(10), nullable=False)
    looking_for = db.Column(db.String(10), nullable=False)
    about = db.Column(db.String(500))
    photo = db.Column(db.String(255))
    is_hidden = db.Column(db.Boolean, default=False)