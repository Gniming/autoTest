from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from models import db, Project

# 创建蓝图
project_bp = Blueprint('project', __name__)

@project_bp.route('', methods=['GET'])
@login_required
def get_projects():
    """获取项目列表"""
    projects = Project.query.order_by(Project.created_at.desc()).all()
    return [
        {
            'id': project.id,
            'name': project.name,
            'description': project.description,
            'creator_id': project.creator_id,
            'created_at': project.created_at.isoformat(),
            'updated_at': project.updated_at.isoformat()
        } for project in projects
    ]

@project_bp.route('', methods=['POST'])
@login_required
def create_project():
    """创建项目"""
    data = request.get_json()
    name = data.get('name')
    description = data.get('description')
    
    if not name:
        return jsonify({'code': 1, 'msg': 'Project name is required'}), 400
    
    if Project.query.filter_by(name=name).first():
        return jsonify({'code': 1, 'msg': 'Project name already exists'}), 400
    
    new_project = Project(
        name=name,
        description=description,
        creator_id=current_user.id
    )
    
    db.session.add(new_project)
    db.session.commit()
    
    return {
        'id': new_project.id,
        'name': new_project.name,
        'description': new_project.description,
        'creator_id': new_project.creator_id,
        'created_at': new_project.created_at.isoformat(),
        'updated_at': new_project.updated_at.isoformat()
    }

@project_bp.route('/<id>', methods=['GET'])
@login_required
def get_project(id):
    """获取单个项目"""
    project = Project.query.get_or_404(id)
    return {
        'id': project.id,
        'name': project.name,
        'description': project.description,
        'creator_id': project.creator_id,
        'created_at': project.created_at.isoformat(),
        'updated_at': project.updated_at.isoformat()
    }

@project_bp.route('/<id>', methods=['PUT'])
@login_required
def update_project(id):
    """更新项目"""
    project = Project.query.get_or_404(id)
    data = request.get_json()
    name = data.get('name')
    description = data.get('description')
    
    if name:
        existing = Project.query.filter(Project.name == name, Project.id != id).first()
        if existing:
            return jsonify({'code': 1, 'msg': 'Project name already exists'}), 400
        project.name = name
    
    if description is not None:
        project.description = description
    
    db.session.commit()
    
    return {
        'id': project.id,
        'name': project.name,
        'description': project.description,
        'creator_id': project.creator_id,
        'created_at': project.created_at.isoformat(),
        'updated_at': project.updated_at.isoformat()
    }

@project_bp.route('/<id>', methods=['DELETE'])
@login_required
def delete_project(id):
    """删除项目"""
    project = Project.query.get_or_404(id)
    db.session.delete(project)
    db.session.commit()
    return {'message': 'Project deleted successfully'}
