from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from models import db, TestCase, CaseStep, RequestData, Extract, AssertRule
import json

# 创建蓝图
step_bp = Blueprint('step', __name__)

@step_bp.route('/cases/<case_id>/steps', methods=['GET'])
@login_required
def get_case_steps(case_id):
    """获取测试用例的步骤列表"""
    TestCase.query.get_or_404(case_id)
    steps = CaseStep.query.filter_by(case_id=case_id).order_by(CaseStep.sort).all()
    return [
        {
            'id': step.id,
            'case_id': step.case_id,
            'api_id': step.api_id,
            'api_id1': step.api_id,
            'api_id2': 1,
            'step_type': step.step_type,
            'name': step.name,
            'sort': step.sort,
            'enabled': step.enabled,
            'creator_id': step.creator_id,
            'created_at': step.created_at.isoformat(),
            'updated_at': step.updated_at.isoformat()
        } for step in steps
    ]

@step_bp.route('/cases/<case_id>/steps', methods=['POST'])
@login_required
def create_step(case_id):
    """创建用例步骤"""
    TestCase.query.get_or_404(case_id)
    data = request.get_json()
    step_type = data.get('step_type', 'request')
    name = data.get('name')
    api_id = data.get('api_id')
    sort = data.get('sort', 0)
    enabled = data.get('enabled', True)
    
    if step_type not in ['request', 'extract', 'wait', 'assert', 'script']:
        return jsonify({'code': 1, 'msg': 'Invalid step type'}), 400
    
    new_step = CaseStep(
        case_id=case_id,
        api_id=api_id,
        step_type=step_type,
        name=name,
        sort=sort,
        enabled=enabled,
        creator_id=current_user.id
    )
    
    db.session.add(new_step)
    db.session.commit()
    
    return {
        'id': new_step.id,
        'case_id': new_step.case_id,
        'api_id': new_step.api_id,
        'step_type': new_step.step_type,
        'name': new_step.name,
        'sort': new_step.sort,
        'enabled': new_step.enabled,
        'creator_id': new_step.creator_id,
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
        'api_id': step.api_id,
        'step_type': step.step_type,
        'name': step.name,
        'sort': step.sort,
        'enabled': step.enabled,
        'creator_id': step.creator_id,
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
    api_id = data.get('api_id')
    sort = data.get('sort')
    enabled = data.get('enabled')
    
    if step_type:
        if step_type not in ['request', 'extract', 'wait', 'assert', 'script']:
            return jsonify({'code': 1, 'msg': 'Invalid step type'}), 400
        step.step_type = step_type
    
    if name is not None:
        step.name = name
    
    if api_id is not None:
        step.api_id = api_id
    
    if sort is not None:
        step.sort = sort
    
    if enabled is not None:
        step.enabled = enabled
    
    db.session.commit()
    
    return {
        'id': step.id,
        'case_id': step.case_id,
        'api_id': step.api_id,
        'step_type': step.step_type,
        'name': step.name,
        'sort': step.sort,
        'enabled': step.enabled,
        'creator_id': step.creator_id,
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

@step_bp.route('/cases/<case_id>/steps/order', methods=['PUT'])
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

@step_bp.route('/steps/<step_id>/request', methods=['PUT'])
@login_required
def save_step_request(step_id):
    """保存请求配置"""
    CaseStep.query.get_or_404(step_id)
    data = request.get_json()
    headers = data.get('headers', {})
    params = data.get('params', {})
    body = data.get('data', '')
    files = data.get('files', [])
    timeout = data.get('timeout', 30)
    
    try:
        headers_str = json.dumps(headers)
        params_str = json.dumps(params)
        files_str = json.dumps(files)
    except json.JSONDecodeError:
        return jsonify({'code': 1, 'msg': 'Invalid JSON format'}), 400
    
    request_data = RequestData.query.filter_by(step_id=step_id).first()
    if request_data:
        request_data.headers = headers_str
        request_data.params = params_str
        request_data.data = body
        request_data.files = files_str
        request_data.timeout = timeout
    else:
        request_data = RequestData(
            step_id=step_id,
            headers=headers_str,
            params=params_str,
            data=body,
            files=files_str,
            timeout=timeout,
            creator_id=current_user.id
        )
        db.session.add(request_data)
    
    db.session.commit()
    return {'message': 'Request config saved successfully'}

@step_bp.route('/steps/<step_id>/request', methods=['DELETE'])
@login_required
def delete_step_request(step_id):
    """删除请求配置"""
    CaseStep.query.get_or_404(step_id)
    request_data = RequestData.query.filter_by(step_id=step_id).first()
    if request_data:
        db.session.delete(request_data)
        db.session.commit()
        return {'message': 'Request config deleted successfully'}
    
    return {'message': 'Request config not found'}, 404

@step_bp.route('/steps/<step_id>/extracts', methods=['POST'])
@login_required
def save_step_extracts(step_id):
    """保存提取规则"""
    CaseStep.query.get_or_404(step_id)
    data = request.get_json()
    extracts = data.get('extracts', [])
    
    if not isinstance(extracts, list):
        return jsonify({'code': 1, 'msg': 'Extracts must be an array'}), 400
    
    Extract.query.filter_by(step_id=step_id).delete()
    
    for extract_data in extracts:
        var_name = extract_data.get('var_name')
        expression = extract_data.get('expression')
        scope = extract_data.get('scope', 'case')
        
        if var_name and expression:
            new_extract = Extract(
                step_id=step_id,
                var_name=var_name,
                expression=expression,
                scope=scope,
                creator_id=current_user.id
            )
            db.session.add(new_extract)
    
    db.session.commit()
    return {'message': 'Extracts saved successfully'}

@step_bp.route('/extracts/<extract_id>', methods=['DELETE'])
@login_required
def delete_extract(extract_id):
    """删除提取规则"""
    extract = Extract.query.get_or_404(extract_id)
    db.session.delete(extract)
    db.session.commit()
    return {'message': 'Extract rule deleted successfully'}

@step_bp.route('/steps/<step_id>/asserts', methods=['POST'])
@login_required
def save_step_asserts(step_id):
    """保存断言规则"""
    CaseStep.query.get_or_404(step_id)
    data = request.get_json()
    asserts = data.get('asserts', [])
    
    if not isinstance(asserts, list):
        return jsonify({'code': 1, 'msg': 'Asserts must be an array'}), 400
    
    AssertRule.query.filter_by(step_id=step_id).delete()
    
    for assert_data in asserts:
        assert_type = assert_data.get('assert_type')
        expect_value = assert_data.get('expect_value')
        actual_source = assert_data.get('actual_source', 'response_body')
        description = assert_data.get('description')
        
        if assert_type:
            new_assert = AssertRule(
                step_id=step_id,
                assert_type=assert_type,
                expect_value=expect_value,
                actual_source=actual_source,
                description=description,
                creator_id=current_user.id
            )
            db.session.add(new_assert)
    
    db.session.commit()
    return {'message': 'Assert rules saved successfully'}

@step_bp.route('/asserts/<assert_id>', methods=['DELETE'])
@login_required
def delete_assert(assert_id):
    """删除断言规则"""
    assert_rule = AssertRule.query.get_or_404(assert_id)
    db.session.delete(assert_rule)
    db.session.commit()
    return {'message': 'Assert rule deleted successfully'}
