from flask import Blueprint, request, jsonify
from flask_login import login_required
from models import db, TestCase, CaseStep, StepConfig
import json

# 创建蓝图
step_bp = Blueprint('step', __name__)

@step_bp.route('/cases/<case_id>/steps', methods=['POST'])
@login_required
def create_step(case_id):
    """创建用例步骤"""
    TestCase.query.get_or_404(case_id)
    data = request.get_json()
    step_type = data.get('step_type', 'request')
    name = data.get('name')
    sort = data.get('sort', 0)
    enabled = data.get('enabled', True)
    
    # 检查步骤类型是否有效
    if step_type not in ['request', 'wait', 'script']:
        return jsonify({'code': 1, 'msg': 'Invalid step type'}), 400
    
    new_step = CaseStep(
        case_id=case_id,
        step_type=step_type,
        name=name,
        sort=sort,
        enabled=enabled
    )
    
    db.session.add(new_step)
    db.session.commit()
    
    return {
        'id': new_step.id,
        'case_id': new_step.case_id,
        'step_type': new_step.step_type,
        'name': new_step.name,
        'sort': new_step.sort,
        'enabled': new_step.enabled,
        'created_at': new_step.created_at.isoformat(),
        'updated_at': new_step.updated_at.isoformat()
    }

@step_bp.route('/steps/<id>', methods=['GET'])
@login_required
def get_step(id):
    """获取单个步骤"""
    step = CaseStep.query.get_or_404(id)
    return {
        'id': step.id,
        'case_id': step.case_id,
        'step_type': step.step_type,
        'name': step.name,
        'sort': step.sort,
        'enabled': step.enabled,
        'created_at': step.created_at.isoformat(),
        'updated_at': step.updated_at.isoformat()
    }

@step_bp.route('/steps/<id>', methods=['PUT'])
@login_required
def update_step(id):
    """更新步骤"""
    step = CaseStep.query.get_or_404(id)
    data = request.get_json()
    step_type = data.get('step_type')
    name = data.get('name')
    sort = data.get('sort')
    enabled = data.get('enabled')
    
    if step_type:
        if step_type not in ['request', 'wait', 'script']:
            return jsonify({'code': 1, 'msg': 'Invalid step type'}), 400
        step.step_type = step_type
    
    if name is not None:
        step.name = name
    
    if sort is not None:
        step.sort = sort
    
    if enabled is not None:
        step.enabled = enabled
    
    db.session.commit()
    
    return {
        'id': step.id,
        'case_id': step.case_id,
        'step_type': step.step_type,
        'name': step.name,
        'sort': step.sort,
        'enabled': step.enabled,
        'created_at': step.created_at.isoformat(),
        'updated_at': step.updated_at.isoformat()
    }

@step_bp.route('/steps/<id>', methods=['DELETE'])
@login_required
def delete_step(id):
    """删除步骤"""
    step = CaseStep.query.get_or_404(id)
    db.session.delete(step)
    db.session.commit()
    return {'message': 'Step deleted successfully'}

@step_bp.route('/cases/<case_id>/steps/sort', methods=['PUT'])
@login_required
def sort_steps(case_id):
    """排序步骤"""
    TestCase.query.get_or_404(case_id)
    data = request.get_json()
    steps = data.get('steps')
    
    if not steps or not isinstance(steps, list):
        return jsonify({'code': 1, 'msg': 'Invalid steps data'}), 400
    
    for step_data in steps:
        step_id = step_data.get('id')
        sort = step_data.get('sort', 0)
        if step_id:
            step = CaseStep.query.get(step_id)
            if step and step.case_id == int(case_id):
                step.sort = sort
    
    db.session.commit()
    return {'message': 'Steps sorted successfully'}

@step_bp.route('/steps/<step_id>/full-config/<env_id>', methods=['GET'])
@step_bp.route('/steps/<step_id>/full-config', methods=['GET'])
def get_step_full_config(step_id, env_id=None):
    """获取步骤完整配置"""
    step = CaseStep.query.get_or_404(step_id)
    
    # 先找特定环境配置，如果没有再找默认配置
    config = StepConfig.query.filter_by(step_id=step_id, env_id=env_id).first()
    if not config and env_id:
        # 找不到特定环境，找默认配置
        config = StepConfig.query.filter_by(step_id=step_id, env_id=None).first()
    
    if not config:
        # 返回默认空配置
        return {
            'step_id': step_id,
            'env_id': env_id,
            'method': 'GET',
            'path': '',
            'headers': '{}',
            'params': '{}',
            'data': '{}',
            'files': '[]',
            'timeout': 30,
            'extracts': '[]',
            'asserts': '[]'
        }
    
    return {
        'id': config.id,
        'step_id': config.step_id,
        'env_id': config.env_id,
        'method': config.method,
        'path': config.path,
        'headers': config.headers or '{}',
        'params': config.params or '{}',
        'data': config.data or '{}',
        'files': config.files or '[]',
        'timeout': config.timeout,
        'extracts': config.extracts or '[]',
        'asserts': config.asserts or '[]'
    }

@step_bp.route('/steps/<step_id>/request', methods=['POST'])
@login_required
def save_step_request(step_id):
    """保存请求配置"""
    CaseStep.query.get_or_404(step_id)
    data = request.get_json()
    env_id = data.get('env_id')
    method = data.get('method', 'GET')
    path = data.get('path', '')
    headers = data.get('headers', '{}')
    params = data.get('params', '{}')
    data = data.get('data', '{}')
    files = data.get('files', '[]')
    timeout = data.get('timeout', 30)
    
    # 验证JSON格式
    try:
        json.loads(headers)
        json.loads(params)
        json.loads(data)
        json.loads(files)
    except json.JSONDecodeError:
        return jsonify({'code': 1, 'msg': 'Invalid JSON format'}), 400
    
    # 查找或创建配置
    config = StepConfig.query.filter_by(step_id=step_id, env_id=env_id).first()
    if config:
        # 更新配置
        config.method = method
        config.path = path
        config.headers = headers
        config.params = params
        config.data = data
        config.files = files
        config.timeout = timeout
    else:
        # 创建新配置
        config = StepConfig(
            step_id=step_id,
            env_id=env_id,
            method=method,
            path=path,
            headers=headers,
            params=params,
            data=data,
            files=files,
            timeout=timeout
        )
        db.session.add(config)
    
    db.session.commit()
    return {'message': 'Request config saved successfully'}

@step_bp.route('/steps/<step_id>/extracts', methods=['POST'])
@login_required
def save_step_extracts(step_id):
    """保存提取规则"""
    CaseStep.query.get_or_404(step_id)
    data = request.get_json()
    env_id = data.get('env_id')
    extracts = data.get('extracts', '[]')
    
    # 验证JSON格式
    try:
        extracts_data = json.loads(extracts)
        if not isinstance(extracts_data, list):
            raise ValueError("Extracts must be an array")
    except (json.JSONDecodeError, ValueError) as e:
        return jsonify({'code': 1, 'msg': f'Invalid extracts format: {str(e)}'}), 400
    
    # 查找或创建配置
    config = StepConfig.query.filter_by(step_id=step_id, env_id=env_id).first()
    if config:
        config.extracts = extracts
    else:
        # 创建新配置
        config = StepConfig(
            step_id=step_id,
            env_id=env_id,
            extracts=extracts
        )
        db.session.add(config)
    
    db.session.commit()
    return {'message': 'Extracts saved successfully'}

@step_bp.route('/steps/<step_id>/asserts', methods=['POST'])
@login_required
def save_step_asserts(step_id):
    """保存断言规则"""
    CaseStep.query.get_or_404(step_id)
    data = request.get_json()
    env_id = data.get('env_id')
    asserts = data.get('asserts', '[]')
    
    # 验证JSON格式
    try:
        asserts_data = json.loads(asserts)
        if not isinstance(asserts_data, list):
            raise ValueError("Asserts must be an array")
    except (json.JSONDecodeError, ValueError) as e:
        return jsonify({'code': 1, 'msg': f'Invalid asserts format: {str(e)}'}), 400
    
    # 查找或创建配置
    config = StepConfig.query.filter_by(step_id=step_id, env_id=env_id).first()
    if config:
        config.asserts = asserts
    else:
        # 创建新配置
        config = StepConfig(
            step_id=step_id,
            env_id=env_id,
            asserts=asserts
        )
        db.session.add(config)
    
    db.session.commit()
    return {'message': 'Asserts saved successfully'}
