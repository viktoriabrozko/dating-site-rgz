import os
import re
import uuid
from flask import Blueprint, request, jsonify, session, current_app
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from db import db
from db.models import User, Profile

dating = Blueprint('dating', __name__)


def get_user():
    user_id = session.get('user_id')

    if not user_id:
        return None

    return User.query.get(user_id)


def get_profile():
    user = get_user()

    if not user:
        return None

    return Profile.query.filter_by(user_id=user.id).first()


def profile_data(profile):
    return {
        'id': profile.id,
        'name': profile.name,
        'age': profile.age,
        'sex': profile.sex,
        'looking_for': profile.looking_for,
        'about': profile.about,
        'photo': profile.photo,
        'is_hidden': profile.is_hidden
    }


@dating.route('/api/register', methods=['POST'])
def api_register():
    data = request.get_json()

    if not data:
        return jsonify({'error': 'Не переданы данные'}), 400

    login = data.get('login', '').strip()
    password = data.get('password', '')

    if not login or not password:
        return jsonify({'error': 'Заполните логин и пароль'}), 400

    if not re.fullmatch(r'[A-Za-z0-9!@#$%^&*()_+=.-]{3,30}', login):
        return jsonify({'error': 'Логин должен содержать от 3 до 30 допустимых символов'}), 400

    if not re.fullmatch(r'[A-Za-z0-9!@#$%^&*()_+=.-]{6,50}', password):
        return jsonify({'error': 'Пароль должен содержать от 6 до 50 допустимых символов'}), 400

    user_exists = User.query.filter_by(login=login).first()

    if user_exists:
        return jsonify({'error': 'Такой логин уже существует'}), 400

    password_hash = generate_password_hash(password)

    user = User(
        login=login,
        password=password_hash
    )

    db.session.add(user)
    db.session.commit()

    session['user_id'] = user.id

    return jsonify({'message': 'Регистрация выполнена'}), 201


@dating.route('/api/login', methods=['POST'])
def api_login():
    data = request.get_json()

    if not data:
        return jsonify({'error': 'Не переданы данные'}), 400

    login = data.get('login', '').strip()
    password = data.get('password', '')

    if not login or not password:
        return jsonify({'error': 'Заполните логин и пароль'}), 400

    user = User.query.filter_by(login=login).first()

    if user:
        if check_password_hash(user.password, password):
            session['user_id'] = user.id
            return jsonify({'message': 'Вход выполнен'})

    return jsonify({'error': 'Неверный логин или пароль'}), 401


@dating.route('/api/logout', methods=['POST'])
def api_logout():
    session.clear()
    return jsonify({'message': 'Выход выполнен'})


@dating.route('/api/me', methods=['GET'])
def api_me():
    user = get_user()

    if not user:
        return jsonify({'error': 'Необходима авторизация'}), 401

    profile = Profile.query.filter_by(user_id=user.id).first()

    result = {
        'id': user.id,
        'login': user.login,
        'profile': None
    }

    if profile:
        result['profile'] = profile_data(profile)

    return jsonify(result)


@dating.route('/api/profile', methods=['GET', 'PUT'])
def api_profile():
    user = get_user()

    if not user:
        return jsonify({'error': 'Необходима авторизация'}), 401

    profile = Profile.query.filter_by(user_id=user.id).first()

    if request.method == 'GET':
        if not profile:
            return jsonify({'profile': None})

        return jsonify({'profile': profile_data(profile)})

    name = request.form.get('name', '').strip()
    age = request.form.get('age', '').strip()
    sex = request.form.get('sex', '')
    looking_for = request.form.get('looking_for', '')
    about = request.form.get('about', '').strip()

    if not name or not age or not sex or not looking_for:
        return jsonify({'error': 'Заполните обязательные поля'}), 400

    if len(name) > 50:
        return jsonify({'error': 'Имя не должно превышать 50 символов'}), 400

    if not age.isdigit() or int(age) < 18 or int(age) > 100:
        return jsonify({'error': 'Возраст должен быть от 18 до 100 лет'}), 400

    if sex not in ['Мужской', 'Женский']:
        return jsonify({'error': 'Выберите свой пол'}), 400

    if looking_for not in ['Мужской', 'Женский']:
        return jsonify({'error': 'Выберите пол для поиска'}), 400

    if len(about) > 500:
        return jsonify({'error': 'Описание не должно превышать 500 символов'}), 400

    if not profile:
        profile = Profile(user_id=user.id)

    profile.name = name
    profile.age = int(age)
    profile.sex = sex
    profile.looking_for = looking_for
    profile.about = about

    photo = request.files.get('photo')

    if photo and photo.filename:
        filename = secure_filename(photo.filename)
        extension = filename.rsplit('.', 1)[-1].lower()

        if extension not in ['jpg', 'jpeg', 'png', 'webp']:
            return jsonify({'error': 'Разрешены только JPG, PNG и WEBP'}), 400

        new_filename = str(uuid.uuid4()) + '.' + extension
        photo.save(os.path.join(current_app.config['UPLOAD_FOLDER'], new_filename))
        profile.photo = new_filename

    db.session.add(profile)
    db.session.commit()

    return jsonify({
        'message': 'Анкета сохранена',
        'profile': profile_data(profile)
    })


@dating.route('/api/profile/visibility', methods=['PATCH'])
def api_visibility():
    user = get_user()

    if not user:
        return jsonify({'error': 'Необходима авторизация'}), 401

    profile = Profile.query.filter_by(user_id=user.id).first()

    if not profile:
        return jsonify({'error': 'Сначала заполните анкету'}), 400

    data = request.get_json()

    if not data or 'is_hidden' not in data:
        return jsonify({'error': 'Не передано состояние анкеты'}), 400

    profile.is_hidden = bool(data['is_hidden'])
    db.session.commit()

    return jsonify({'message': 'Настройки анкеты изменены'})


@dating.route('/api/account', methods=['DELETE'])
def api_delete_account():
    user = get_user()

    if not user:
        return jsonify({'error': 'Необходима авторизация'}), 401

    db.session.delete(user)
    db.session.commit()
    session.clear()

    return jsonify({'message': 'Аккаунт удалён'})


@dating.route('/api/profiles', methods=['GET'])
def api_profiles():
    user = get_user()

    if not user:
        return jsonify({'error': 'Необходима авторизация'}), 401

    my_profile = Profile.query.filter_by(user_id=user.id).first()

    if not my_profile:
        return jsonify({'error': 'Сначала заполните свою анкету'}), 400

    name = request.args.get('name', '').strip()
    age_from = request.args.get('age_from', '').strip()
    age_to = request.args.get('age_to', '').strip()
    offset = request.args.get('offset', '0')

    if not offset.isdigit():
        return jsonify({'error': 'Неверный номер страницы'}), 400

    query = Profile.query.filter(
        Profile.user_id != user.id,
        Profile.is_hidden == False,
        Profile.sex == my_profile.looking_for,
        Profile.looking_for == my_profile.sex
    )

    if name:
        query = query.filter(Profile.name.ilike('%' + name + '%'))

    if age_from:
        if not age_from.isdigit() or int(age_from) < 18 or int(age_from) > 100:
            return jsonify({'error': 'Неверный минимальный возраст'}), 400
        query = query.filter(Profile.age >= int(age_from))

    if age_to:
        if not age_to.isdigit() or int(age_to) < 18 or int(age_to) > 100:
            return jsonify({'error': 'Неверный максимальный возраст'}), 400
        query = query.filter(Profile.age <= int(age_to))

    if age_from and age_to and int(age_from) > int(age_to):
        return jsonify({'error': 'Минимальный возраст не может быть больше максимального'}), 400

    total_count = query.count()

    profiles = query.order_by(Profile.id).offset(int(offset)).limit(3).all()

    result = []

    for profile in profiles:
        result.append({
            'id': profile.id,
            'name': profile.name,
            'age': profile.age,
            'sex': profile.sex,
            'about': profile.about,
            'photo': profile.photo
        })

    return jsonify({
        'profiles': result,
        'next_offset': int(offset) + len(result),
        'has_next': int(offset) + len(result) < total_count
    })