from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

# 创建SQLAlchemy实例
db = SQLAlchemy()

class User(db.Model, UserMixin):
    __tablename__ = 'user'
    __table_args__ = {'extend_existing': True, 'mysql_charset': 'utf8mb4'}
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='Primary Key ID || 主键ID')
    username = db.Column(db.String(50), nullable=False, unique=True, comment='Username || 用户名')
    password_hash = db.Column(db.String(255), nullable=False, comment='Password Hash || 密码哈希值')
    email = db.Column(db.String(100), unique=True, comment='Email || 邮箱')
    nickname = db.Column(db.String(50), comment='Nickname || 昵称')
    role = db.Column(db.Enum('admin', 'user', 'viewer'), nullable=False, default='user', comment='Role || 角色')
    is_active = db.Column(db.Boolean, default=True, comment='Is Active || 是否激活')
    creator_id = db.Column(db.Integer, comment='Creator ID || 创建者ID')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, comment='Created At || 创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment='Updated At || 更新时间')
    last_login = db.Column(db.DateTime, comment='Last Login Time || 最后登录时间')
    
    def __repr__(self):
        return f'<User {self.username}>'

class Project(db.Model):
    __tablename__ = 'project'
    __table_args__ = {'extend_existing': True, 'mysql_charset': 'utf8mb4'}
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='Primary Key ID || 主键ID')
    name = db.Column(db.String(100), nullable=False, comment='Project Name || 项目名称')
    description = db.Column(db.Text, comment='Description || 描述')
    creator_id = db.Column(db.Integer, comment='Creator ID || 创建者ID')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, comment='Created At || 创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment='Updated At || 更新时间')
    
    # 关系
    apis = db.relationship('Api', backref='project', lazy=True, cascade='all, delete-orphan')
    test_cases = db.relationship('TestCase', backref='project', lazy=True, cascade='all, delete-orphan')
    tasks = db.relationship('Task', backref='project', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Project {self.name}>'

class Env(db.Model):
    __tablename__ = 'env'
    __table_args__ = {'extend_existing': True, 'mysql_charset': 'utf8mb4'}
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='Primary Key ID || 主键ID')
    name = db.Column(db.String(50), nullable=False, comment='Environment Name || 环境名称')
    base_url = db.Column(db.String(255), nullable=False, comment='Base URL || 基础URL')
    description = db.Column(db.String(255), comment='Description || 描述')
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), comment='Project ID || 项目ID')
    creator_id = db.Column(db.Integer, comment='Creator ID || 创建者ID')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, comment='Created At || 创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment='Updated At || 更新时间')
    
    # 关系
    project = db.relationship('Project', backref='envs', lazy=True)
    
    def __repr__(self):
        return f'<Env {self.name}>'

class Api(db.Model):
    __tablename__ = 'api'
    __table_args__ = {'extend_existing': True, 'mysql_charset': 'utf8mb4'}
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='Primary Key ID || 主键ID')
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=False, comment='Project ID || 项目ID')
    name = db.Column(db.String(100), nullable=False, comment='API Name || 接口名称')
    method = db.Column(db.Enum('GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'HEAD', 'OPTIONS'), nullable=False, comment='HTTP Method || 请求方法')
    path = db.Column(db.String(255), nullable=False, comment='API Path || 接口路径')
    description = db.Column(db.Text, comment='Description || 描述')
    creator_id = db.Column(db.Integer, comment='Creator ID || 创建者ID')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, comment='Created At || 创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment='Updated At || 更新时间')
    
    # 关系
    test_cases = db.relationship('TestCase', backref='api', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Api {self.name}>'

class TestCase(db.Model):
    __tablename__ = 'test_case'
    __table_args__ = {'extend_existing': True, 'mysql_charset': 'utf8mb4'}
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='Primary Key ID || 主键ID')
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=False, comment='Project ID || 项目ID')
    api_id = db.Column(db.Integer, db.ForeignKey('api.id'), nullable=True, comment='API ID || 接口ID')
    name = db.Column(db.String(200), nullable=False, comment='Case Name || 用例名称')
    description = db.Column(db.Text, comment='Description || 描述')
    sort = db.Column(db.Integer, default=0, comment='Sort Order || 排序')
    creator_id = db.Column(db.Integer, comment='Creator ID || 创建者ID')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, comment='Created At || 创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment='Updated At || 更新时间')
    
    # 关系
    steps = db.relationship('CaseStep', backref='test_case', lazy=True, cascade='all, delete-orphan', order_by='CaseStep.sort')
    
    def __repr__(self):
        return f'<TestCase {self.name}>'

class CaseStep(db.Model):
    __tablename__ = 'case_step'
    __table_args__ = {'extend_existing': True, 'mysql_charset': 'utf8mb4'}
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='Primary Key ID || 主键ID')
    case_id = db.Column(db.Integer, db.ForeignKey('test_case.id'), nullable=False, comment='Test Case ID || 用例ID')
    api_id = db.Column(db.Integer, db.ForeignKey('api.id'), nullable=True, comment='API ID || 关联的API ID')
    step_type = db.Column(db.Enum('request', 'extract', 'wait', 'assert', 'script'), nullable=False, default='request', comment='Step Type || 步骤类型')
    name = db.Column(db.String(200), comment='Step Name || 步骤名称')
    sort = db.Column(db.Integer, default=0, comment='Execution Order || 执行顺序')
    enabled = db.Column(db.Boolean, default=True, comment='Enabled || 是否启用')
    creator_id = db.Column(db.Integer, comment='Creator ID || 创建者ID')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, comment='Created At || 创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment='Updated At || 更新时间')
    
    # 关系
    api = db.relationship('Api', backref='case_steps', lazy=True)
    request_data = db.relationship('RequestData', backref='case_step', lazy=True, cascade='all, delete-orphan', uselist=False)
    extracts = db.relationship('Extract', backref='case_step', lazy=True, cascade='all, delete-orphan')
    assert_rules = db.relationship('AssertRule', backref='case_step', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<CaseStep {self.name}>'

class Task(db.Model):
    __tablename__ = 'task'
    __table_args__ = {'extend_existing': True, 'mysql_charset': 'utf8mb4'}
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='Primary Key ID || 主键ID')
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=False, comment='Project ID || 项目ID')
    case_id = db.Column(db.Integer, db.ForeignKey('test_case.id'), nullable=True, comment='Case ID || 用例ID')
    env_id = db.Column(db.Integer, db.ForeignKey('env.id'), nullable=False, comment='Execution Environment ID || 执行环境ID')
    name = db.Column(db.String(200), nullable=False, comment='Task Name || 任务名称')
    creator_id = db.Column(db.Integer, comment='Creator ID || 创建者ID')
    trigger_type = db.Column(db.Enum('manual', 'cron'), default='manual', comment='Trigger Type || 触发类型')
    cron_expr = db.Column(db.String(100), comment='Cron Expression || 定时任务表达式')
    status = db.Column(db.Enum('pending', 'running', 'success', 'failed', 'stopped'), default='pending', comment='Task Status || 任务状态')
    start_time = db.Column(db.DateTime, comment='Start Time || 开始时间')
    end_time = db.Column(db.DateTime, comment='End Time || 结束时间')
    duration = db.Column(db.Integer, comment='Duration Seconds || 执行时长（秒）')
    total_cases = db.Column(db.Integer, default=0, comment='Total Cases || 总用例数')
    pass_count = db.Column(db.Integer, default=0, comment='Pass Count || 通过用例数')
    fail_count = db.Column(db.Integer, default=0, comment='Fail Count || 失败用例数')
    log_path = db.Column(db.String(500), comment='Log Path || 日志路径')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, comment='Created At || 创建时间')
    
    def __repr__(self):
        return f'<Task {self.name}>'

class RequestData(db.Model):
    __tablename__ = 'request_data'
    __table_args__ = {'extend_existing': True, 'mysql_charset': 'utf8mb4'}
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='Primary Key ID || 主键ID')
    step_id = db.Column(db.Integer, db.ForeignKey('case_step.id', ondelete='CASCADE'), nullable=False, comment='Step ID || 所属步骤ID')
    headers = db.Column(db.Text, comment='Headers JSON || 请求头 JSON 字符串')
    params = db.Column(db.Text, comment='Query Params JSON || 查询参数 JSON 字符串')
    data = db.Column(db.Text, comment='Body Data || 请求体 JSON 或 Form 数据')
    files = db.Column(db.Text, comment='Files JSON || 上传文件配置 JSON')
    timeout = db.Column(db.Integer, default=30, comment='Timeout Seconds || 超时时间（秒）')
    creator_id = db.Column(db.Integer, comment='Creator ID || 创建者ID')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, comment='Created At || 创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment='Updated At || 更新时间')
    
    def __repr__(self):
        return f'<RequestData {self.id}>'

class Extract(db.Model):
    __tablename__ = 'extract'
    __table_args__ = {'extend_existing': True, 'mysql_charset': 'utf8mb4'}
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='Primary Key ID || 主键ID')
    step_id = db.Column(db.Integer, db.ForeignKey('case_step.id', ondelete='CASCADE'), nullable=False, comment='Step ID || 所属步骤ID')
    var_name = db.Column(db.String(100), nullable=False, comment='Variable Name || 变量名称')
    expression = db.Column(db.Text, nullable=False, comment='Extract Expression || 提取表达式（jsonpath / regex 等）')
    scope = db.Column(db.Enum('case', 'global'), default='case', comment='Variable Scope || 变量作用域（case:用例内, global:全局）')
    creator_id = db.Column(db.Integer, comment='Creator ID || 创建者ID')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, comment='Created At || 创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment='Updated At || 更新时间')
    
    def __repr__(self):
        return f'<Extract {self.var_name}>'

class AssertRule(db.Model):
    __tablename__ = 'assert_rule'
    __table_args__ = {'extend_existing': True, 'mysql_charset': 'utf8mb4'}
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='Primary Key ID || 主键ID')
    step_id = db.Column(db.Integer, db.ForeignKey('case_step.id', ondelete='CASCADE'), nullable=False, comment='Step ID || 所属步骤ID')
    assert_type = db.Column(db.Enum('status_code', 'contain', 'not_contain', 'json_equal', 'json_schema', 'regex', 'length', 'database'), nullable=False, comment='Assertion Type || 断言类型')
    expect_value = db.Column(db.Text, comment='Expected Value || 预期值（根据类型不同格式不同）')
    actual_source = db.Column(db.Enum('response_body', 'response_headers', 'response_status'), default='response_body', comment='Actual Value Source || 实际值来源')
    description = db.Column(db.String(255), comment='Assertion Description || 断言描述')
    creator_id = db.Column(db.Integer, comment='Creator ID || 创建者ID')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, comment='Created At || 创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment='Updated At || 更新时间')
    
    def __repr__(self):
        return f'<AssertRule {self.id}>'
