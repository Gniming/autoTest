from flask import Blueprint, request, jsonify
from flask_login import login_required
from models import db, Project, TestCase, CaseStep
import json

# 创建蓝图
test_case_bp = Blueprint('test_case', __name__)

@test_case_bp.route('/projects/<project_id>/cases', methods=['GET'])
@login_required
def get_cases(project_id):
    """获取项目下的测试用例列表"""
    Project.query.get_or_404(project_id)
    cases = TestCase.query.filter_by(project_id=project_id).order_by(TestCase.sort).all()
    return [
        {
            'id': case.id,
            'project_id': case.project_id,
            'name': case.name,
            'description': case.description,
            'sort': case.sort,
            'created_at': case.created_at.isoformat(),
            'updated_at': case.updated_at.isoformat()
        } for case in cases
    ]

@test_case_bp.route('/projects/<project_id>/cases', methods=['POST'])
@login_required
def create_case(project_id):
    """创建测试用例"""
    Project.query.get_or_404(project_id)
    data = request.get_json()
    name = data.get('name')
    description = data.get('description')
    sort = data.get('sort', 0)
    
    if not name:
        return jsonify({'code': 1, 'msg': 'Case name is required'}), 400
    
    # 检查同一项目下用例名是否已存在
    if TestCase.query.filter_by(project_id=project_id, name=name).first():
        return jsonify({'code': 1, 'msg': 'Case name already exists in this project'}), 400
    
    new_case = TestCase(
        project_id=project_id,
        name=name,
        description=description,
        sort=sort
    )
    
    db.session.add(new_case)
    db.session.commit()
    
    return {
        'id': new_case.id,
        'project_id': new_case.project_id,
        'name': new_case.name,
        'description': new_case.description,
        'sort': new_case.sort,
        'created_at': new_case.created_at.isoformat(),
        'updated_at': new_case.updated_at.isoformat()
    }

@test_case_bp.route('/cases/<id>', methods=['GET'])
@login_required
def get_case(id):
    """获取单个测试用例"""
    case = TestCase.query.get_or_404(id)
    return {
        'id': case.id,
        'project_id': case.project_id,
        'name': case.name,
        'description': case.description,
        'sort': case.sort,
        'created_at': case.created_at.isoformat(),
        'updated_at': case.updated_at.isoformat()
    }

@test_case_bp.route('/cases/<id>', methods=['PUT'])
@login_required
def update_case(id):
    """更新测试用例"""
    case = TestCase.query.get_or_404(id)
    data = request.get_json()
    name = data.get('name')
    description = data.get('description')
    sort = data.get('sort')
    
    if name:
        # 检查同一项目下用例名是否已存在（排除当前用例）
        existing = TestCase.query.filter(
            TestCase.name == name,
            TestCase.project_id == case.project_id,
            TestCase.id != id
        ).first()
        if existing:
            return jsonify({'code': 1, 'msg': 'Case name already exists in this project'}), 400
        case.name = name
    
    if description is not None:
        case.description = description
    
    if sort is not None:
        case.sort = sort
    
    db.session.commit()
    
    return {
        'id': case.id,
        'project_id': case.project_id,
        'name': case.name,
        'description': case.description,
        'sort': case.sort,
        'created_at': case.created_at.isoformat(),
        'updated_at': case.updated_at.isoformat()
    }

@test_case_bp.route('/cases/<id>', methods=['DELETE'])
@login_required
def delete_case(id):
    """删除测试用例"""
    case = TestCase.query.get_or_404(id)
    db.session.delete(case)
    db.session.commit()
    return {'message': 'Test case deleted successfully'}

@test_case_bp.route('/cases/<id>/copy', methods=['POST'])
@login_required
def copy_case(id):
    """复制测试用例"""
    original_case = TestCase.query.get_or_404(id)
    
    # 创建新用例
    new_case = TestCase(
        project_id=original_case.project_id,
        name=f"{original_case.name} (Copy)",
        description=original_case.description,
        sort=original_case.sort
    )
    db.session.add(new_case)
    db.session.flush()  # 获取新用例ID
    
    # 复制用例步骤
    for step in original_case.steps:
        new_step = CaseStep(
            case_id=new_case.id,
            step_type=step.step_type,
            name=step.name,
            sort=step.sort,
            enabled=step.enabled
        )
        db.session.add(new_step)
        db.session.flush()  # 获取新步骤ID
        
        # 复制步骤配置
        for config in step.configs:
            new_config = type(config)(
                step_id=new_step.id,
                env_id=config.env_id,
                method=config.method,
                path=config.path,
                headers=config.headers,
                params=config.params,
                data=config.data,
                files=config.files,
                timeout=config.timeout,
                extracts=config.extracts,
                asserts=config.asserts
            )
            db.session.add(new_config)
    
    db.session.commit()
    
    return {
        'id': new_case.id,
        'project_id': new_case.project_id,
        'name': new_case.name,
        'description': new_case.description,
        'sort': new_case.sort,
        'created_at': new_case.created_at.isoformat(),
        'updated_at': new_case.updated_at.isoformat()
    }

@test_case_bp.route('/cases/<case_id>/steps', methods=['GET'])
@login_required
def get_case_steps(case_id):
    """获取用例的步骤列表"""
    TestCase.query.get_or_404(case_id)
    steps = CaseStep.query.filter_by(case_id=case_id).order_by(CaseStep.sort).all()
    return [
        {
            'id': step.id,
            'case_id': step.case_id,
            'step_type': step.step_type,
            'name': step.name,
            'sort': step.sort,
            'enabled': step.enabled,
            'created_at': step.created_at.isoformat(),
            'updated_at': step.updated_at.isoformat()
        } for step in steps
    ]
