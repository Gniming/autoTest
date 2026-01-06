from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from models import db, Project, Env

# 创建蓝图
env_bp = Blueprint('env', __name__)

@env_bp.route('/envs', methods=['GET'])
@login_required
def get_envs():
    """获取所有环境列表"""
    envs = Env.query.order_by(Env.created_at.desc()).all()
    return [
        {
            'id': env.id,
            'name': env.name,
            'base_url': env.base_url,
            'description': env.description,
            'creator_id': env.creator_id,
            'created_at': env.created_at.isoformat(),
            'updated_at': env.updated_at.isoformat()
        } for env in envs
    ]

@env_bp.route('/envs', methods=['POST'])
@login_required
def create_env():
    """创建新环境"""
    data = request.get_json()
    name = data.get('name')
    base_url = data.get('base_url')
    description = data.get('description')
    project_id = data.get('project_id')
    
    if not name or not base_url:
        return jsonify({'code': 1, 'msg': 'Name and base_url are required'}), 400
    
    if Env.query.filter_by(name=name).first():
        return jsonify({'code': 1, 'msg': 'Environment name already exists'}), 400
    
    new_env = Env(
        name=name,
        base_url=base_url,
        description=description,
        project_id=project_id,
        creator_id=current_user.id
    )
    
    db.session.add(new_env)
    db.session.commit()
    
    return {
        'id': new_env.id,
        'name': new_env.name,
        'base_url': new_env.base_url,
        'description': new_env.description,
        'project_id': new_env.project_id,
        'creator_id': new_env.creator_id,
        'created_at': new_env.created_at.isoformat(),
        'updated_at': new_env.updated_at.isoformat()
    }

@env_bp.route('/projects/<project_id>/envs', methods=['GET'])
@login_required
def get_envs_by_project(project_id):
    """获取指定项目的环境列表"""
    Project.query.get_or_404(project_id)
    envs = Env.query.filter_by(project_id=project_id).order_by(Env.created_at.desc()).all()
    return [
        {
            'id': env.id,
            'name': env.name,
            'base_url': env.base_url,
            'description': env.description,
            'project_id': env.project_id,
            'creator_id': env.creator_id,
            'created_at': env.created_at.isoformat(),
            'updated_at': env.updated_at.isoformat()
        } for env in envs
    ]

@env_bp.route('/envs/<id>', methods=['GET'])
@login_required
def get_env(id):
    """获取单个环境"""
    env = Env.query.get_or_404(id)
    return {
        'id': env.id,
        'name': env.name,
        'base_url': env.base_url,
        'description': env.description,
        'creator_id': env.creator_id,
        'created_at': env.created_at.isoformat(),
        'updated_at': env.updated_at.isoformat()
    }

@env_bp.route('/envs/<id>', methods=['PUT'])
@login_required
def update_env(id):
    """更新环境"""
    env = Env.query.get_or_404(id)
    data = request.get_json()
    name = data.get('name')
    base_url = data.get('base_url')
    description = data.get('description')
    
    if name:
        existing = Env.query.filter(
            Env.name == name,
            Env.id != id
        ).first()
        if existing:
            return jsonify({'code': 1, 'msg': 'Environment name already exists'}), 400
        env.name = name
    
    if base_url:
        env.base_url = base_url
    
    if description is not None:
        env.description = description
    
    db.session.commit()
    
    return {
        'id': env.id,
        'name': env.name,
        'base_url': env.base_url,
        'description': env.description,
        'creator_id': env.creator_id,
        'created_at': env.created_at.isoformat(),
        'updated_at': env.updated_at.isoformat()
    }

@env_bp.route('/envs/<id>', methods=['DELETE'])
@login_required
def delete_env(id):
    """删除环境"""
    env = Env.query.get_or_404(id)
    db.session.delete(env)
    db.session.commit()
    return {'message': 'Environment deleted successfully'}
