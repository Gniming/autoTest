from flask import Blueprint, request, jsonify
from flask_login import login_required
from models import db, TestCase, Task, Project
from utils.execution_engine import ExecutionEngine
from datetime import datetime
import json

# 创建蓝图
task_bp = Blueprint('task', __name__)

@task_bp.route('/cases/<case_id>/run', methods=['POST'])
@login_required
def run_case(case_id):
    """执行测试用例"""
    test_case = TestCase.query.get_or_404(case_id)
    data = request.get_json()
    env_id = data.get('env_id')
    variables = data.get('variables', '{}')
    name = data.get('name', f"Run {test_case.name}")
    
    if not env_id:
        return jsonify({'code': 1, 'msg': 'Environment ID is required'}), 400
    
    # 创建执行任务
    task = Task(
        project_id=test_case.project_id,
        case_id=test_case.id,
        env_id=env_id,
        name=name,
        variables=variables,
        status='running',
        start_time=datetime.utcnow(),
        total_steps=len([step for step in test_case.steps if step.enabled])
    )
    db.session.add(task)
    db.session.flush()  # 获取task.id
    
    try:
        # 执行用例
        engine = ExecutionEngine(task.id)
        result = engine.run()
        
        # 更新任务状态
        task.status = 'success' if result['pass_count'] == task.total_steps else 'failed'
        task.end_time = datetime.utcnow()
        task.duration = int((task.end_time - task.start_time).total_seconds())
        task.pass_count = result['pass_count']
        task.fail_count = result['fail_count']
        task.log = json.dumps(result['log'], ensure_ascii=False, default=str)
        
        db.session.commit()
        
        return {
            'task_id': task.id,
            'status': task.status,
            'pass_count': task.pass_count,
            'fail_count': task.fail_count,
            'total_steps': task.total_steps,
            'duration': task.duration
        }
    except Exception as e:
        # 执行失败，更新任务状态为失败
        task.status = 'failed'
        task.end_time = datetime.utcnow()
        task.duration = int((task.end_time - task.start_time).total_seconds())
        task.log = json.dumps({
            'error': str(e),
            'steps': []
        }, ensure_ascii=False, default=str)
        db.session.commit()
        
        return jsonify({'code': 1, 'msg': f'Execution failed: {str(e)}'}), 500

@task_bp.route('/tasks/<task_id>', methods=['GET'])
@login_required
def get_task(task_id):
    """获取任务详情和报告"""
    task = Task.query.get_or_404(task_id)
    
    return {
        'id': task.id,
        'project_id': task.project_id,
        'case_id': task.case_id,
        'env_id': task.env_id,
        'name': task.name,
        'variables': task.variables,
        'status': task.status,
        'start_time': task.start_time.isoformat() if task.start_time else None,
        'end_time': task.end_time.isoformat() if task.end_time else None,
        'duration': task.duration,
        'pass_count': task.pass_count,
        'fail_count': task.fail_count,
        'total_steps': task.total_steps,
        'log': json.loads(task.log) if task.log else None,
        'created_at': task.created_at.isoformat()
    }

@task_bp.route('/projects/<project_id>/reports', methods=['GET'])
@login_required
def get_project_reports(project_id):
    """获取项目报告列表"""
    Project.query.get_or_404(project_id)
    tasks = Task.query.filter_by(project_id=project_id).order_by(Task.created_at.desc()).all()
    
    return [
        {
            'id': task.id,
            'name': task.name,
            'case_id': task.case_id,
            'env_id': task.env_id,
            'status': task.status,
            'start_time': task.start_time.isoformat() if task.start_time else None,
            'end_time': task.end_time.isoformat() if task.end_time else None,
            'duration': task.duration,
            'pass_count': task.pass_count,
            'fail_count': task.fail_count,
            'total_steps': task.total_steps,
            'created_at': task.created_at.isoformat()
        } for task in tasks
    ]
