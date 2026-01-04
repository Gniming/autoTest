from flask import Blueprint, request, jsonify, session
from flask_bcrypt import Bcrypt
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User
from datetime import datetime

# 创建蓝图
auth_bp = Blueprint('auth', __name__)
bcrypt = Bcrypt()

@auth_bp.route('/login', methods=['POST'])
def login():
    """用户登录接口"""
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'code': 1, 'msg': 'Username and password are required'}), 400
    
    user = User.query.filter_by(username=username).first()
    if user and bcrypt.check_password_hash(user.password_hash, password):
        login_user(user)
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        return {
            'id': user.id,
            'username': user.username,
            'nickname': user.nickname,
            'role': user.role,
            'email': user.email,
            'is_active': user.is_active,
            'last_login': user.last_login.isoformat() if user.last_login else None
        }
    else:
        return jsonify({'code': 1, 'msg': 'Invalid username or password'}), 401

@auth_bp.route('/register', methods=['POST'])
def register():
    """用户注册接口"""
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    email = data.get('email')
    nickname = data.get('nickname')
    
    if not username or not password:
        return jsonify({'code': 1, 'msg': 'Username and password are required'}), 400
    
    # 检查用户名是否已存在
    if User.query.filter_by(username=username).first():
        return jsonify({'code': 1, 'msg': 'Username already exists'}), 400
    
    # 检查邮箱是否已存在
    if email and User.query.filter_by(email=email).first():
        return jsonify({'code': 1, 'msg': 'Email already exists'}), 400
    
    # 创建新用户
    password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
    new_user = User(
        username=username,
        password_hash=password_hash,
        email=email,
        nickname=nickname or username,
        role='user',
        is_active=True
    )
    
    db.session.add(new_user)
    db.session.commit()
    
    return {
        'id': new_user.id,
        'username': new_user.username,
        'nickname': new_user.nickname,
        'role': new_user.role,
        'email': new_user.email
    }

@auth_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    """用户登出接口"""
    logout_user()
    return {'message': 'Logout successfully'}

@auth_bp.route('/me', methods=['GET'])
@login_required
def get_me():
    """获取当前登录用户信息"""
    user = current_user
    return {
        'id': user.id,
        'username': user.username,
        'nickname': user.nickname,
        'role': user.role,
        'email': user.email,
        'is_active': user.is_active,
        'last_login': user.last_login.isoformat() if user.last_login else None,
        'created_at': user.created_at.isoformat(),
        'updated_at': user.updated_at.isoformat()
    }
