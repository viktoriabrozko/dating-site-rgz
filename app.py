import os
from flask import Flask, render_template, redirect, session
from werkzeug.security import generate_password_hash
from db import db
from db.models import User, Profile
from routes import dating

app = Flask(__name__)

app.config['SECRET_KEY'] = 'dating_site_secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///dating.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join('static', 'uploads')

if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

db.init_app(app)

app.register_blueprint(dating)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/register')
def register_page():
    return render_template('register.html')


@app.route('/login')
def login_page():
    return render_template('login.html')


@app.route('/profile')
def profile_page():
    if not session.get('user_id'):
        return redirect('/login')
    return render_template('profile.html')


@app.route('/search')
def search_page():
    if not session.get('user_id'):
        return redirect('/login')
    return render_template('search.html')


def create_demo_users():
    if User.query.count() >= 30:
        return

    names = [
        'Анна', 'Мария', 'Екатерина', 'Дарья', 'Анастасия',
        'Полина', 'Алиса', 'Виктория', 'София', 'Елизавета',
        'Александр', 'Дмитрий', 'Максим', 'Артём', 'Иван',
        'Михаил', 'Кирилл', 'Никита', 'Андрей', 'Даниил',
        'Ольга', 'Ирина', 'Наталья', 'Елена', 'Татьяна',
        'Сергей', 'Павел', 'Роман', 'Егор', 'Владимир'
    ]

    for i in range(30):
        if i < 10 or 20 <= i < 25:
            sex = 'Женский'
            looking_for = 'Мужской'
        else:
            sex = 'Мужской'
            looking_for = 'Женский'

        login = 'demo' + str(i + 1).zfill(2)

        user = User(
            login=login,
            password=generate_password_hash('Demo123!')
        )

        db.session.add(user)
        db.session.flush()

        profile = Profile(
            user_id=user.id,
            name=names[i],
            age=20 + i % 10,
            sex=sex,
            looking_for=looking_for,
            about='Анкета для демонстрации работы сайта.',
            photo=None,
            is_hidden=False
        )

        db.session.add(profile)

    db.session.commit()


with app.app_context():
    db.create_all()
    create_demo_users()


if __name__ == '__main__':
    app.run(debug=True)