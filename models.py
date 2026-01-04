from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# 创建SQLAlchemy实例
db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'user'
    __table_args__ = {'extend_existing': True, 'mysql_charset': 'utf8mb4'}
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='Primary Key ID || 主键ID')
    username = db.Column(db.String(50), nullable=False, unique=True, comment='Username || 用户名')
    password_hash = db.Column(db.String(255), nullable=False, comment='Password Hash || 密码哈希值')
    email = db.Column(db.String(100), unique=True, comment='Email || 邮箱')
    nickname = db.Column(db.String(50), comment='Nickname || 昵称')
    role = db.Column(db.Enum('admin', 'user', 'viewer'), nullable=False, default='user', comment='Role || 角色')
    is_active = db.Column(db.Boolean, default=True, comment='Is Active || 是否激活')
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
    created_at = db.Column(db.DateTime, default=datetime.utcnow, comment='Created At || 创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment='Updated At || 更新时间')
    
    # 关系
    envs = db.relationship('Env', backref='project', lazy=True, cascade='all, delete-orphan')
    test_cases = db.relationship('TestCase', backref='project', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Project {self.name}>'

class Env(db.Model):
    __tablename__ = 'env'
    __table_args__ = {'extend_existing': True, 'mysql_charset': 'utf8mb4'}
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='Primary Key ID || 主键ID')
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=False, comment='Project ID || 项目ID')
    name = db.Column(db.String(50), nullable=False, comment='Environment Name || 环境名称')
    base_url = db.Column(db.String(255), nullable=False, comment='Base URL || 基础URL')
    description = db.Column(db.String(255), comment='Description || 描述')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, comment='Created At || 创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment='Updated At || 更新时间')
    
    def __repr__(self):
        return f'<Env {self.name}>'

class TestCase(db.Model):
    __tablename__ = 'test_case'
    __table_args__ = {'extend_existing': True, 'mysql_charset': 'utf8mb4'}
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='Primary Key ID || 主键ID')
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=False, comment='Project ID || 项目ID')
    name = db.Column(db.String(200), nullable=False, comment='Case Name || 用例名称')
    description = db.Column(db.Text, comment='Description || 描述')
    sort = db.Column(db.Integer, default=0, comment='Sort Order || 排序')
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
    step_type = db.Column(db.Enum('request', 'wait', 'script'), nullable=False, default='request', comment='Step Type || 步骤类型')
    name = db.Column(db.String(200), comment='Step Name || 步骤名称')
    sort = db.Column(db.Integer, default=0, comment='Execution Order || 执行顺序')
    enabled = db.Column(db.Boolean, default=True, comment='Enabled || 是否启用')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, comment='Created At || 创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment='Updated At || 更新时间')
    
    # 关系
    configs = db.relationship('StepConfig', backref='case_step', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<CaseStep {self.name}>'

class StepConfig(db.Model):
    __tablename__ = 'step_config'
    __table_args__ = (
        db.UniqueConstraint('step_id', 'env_id', name='uniq_step_env'),
        {'extend_existing': True, 'mysql_charset': 'utf8mb4'}
    )
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='Primary Key ID || 主键ID')
    step_id = db.Column(db.Integer, db.ForeignKey('case_step.id'), nullable=False, comment='Step ID || 步骤ID')
    env_id = db.Column(db.Integer, db.ForeignKey('env.id'), nullable=True, comment='Environment ID || 环境ID（NULL 表示默认配置）')
    method = db.Column(db.Enum('GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'HEAD', 'OPTIONS'), default='GET', comment='HTTP Method || 请求方法')
    path = db.Column(db.String(500), nullable=False, comment='API Path || 接口路径（如 /api/vehicles）')
    headers = db.Column(db.Text, comment='Headers JSON || 请求头JSON')
    params = db.Column(db.Text, comment='Query Parameters JSON || 查询参数JSON')
    data = db.Column(db.Text, comment='Body Data JSON || 请求体JSON')
    files = db.Column(db.Text, comment='Files JSON || 上传文件JSON')
    timeout = db.Column(db.Integer, default=30, comment='Timeout Seconds || 超时时间（秒）')
    extracts = db.Column(db.Text, comment='Extract Rules JSON Array || 提取规则JSON数组 [{"var_name":"vehicle_id","expression":"$.data.id"}]')
    asserts = db.Column(db.Text, comment='Assert Rules JSON Array || 断言规则JSON数组 [{"type":"status_code","expect":"200"}]')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, comment='Created At || 创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment='Updated At || 更新时间')
    
    def __repr__(self):
        return f'<StepConfig {self.id}>'

class Task(db.Model):
    __tablename__ = 'task'
    __table_args__ = {'extend_existing': True, 'mysql_charset': 'utf8mb4'}
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='Primary Key ID || 主键ID')
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=False, comment='Project ID || 项目ID')
    case_id = db.Column(db.Integer, db.ForeignKey('test_case.id'), nullable=False, comment='Case ID || 用例ID')
    env_id = db.Column(db.Integer, db.ForeignKey('env.id'), nullable=False, comment='Execution Environment ID || 执行环境ID')
    name = db.Column(db.String(200), comment='Task Name || 任务名称（可自动生成）')
    variables = db.Column(db.Text, comment='Runtime Variables JSON || 运行时参数JSON（手动输入或数据驱动）')
    status = db.Column(db.Enum('pending', 'running', 'success', 'failed', 'stopped'), default='pending', comment='Task Status || 任务状态')
    start_time = db.Column(db.DateTime, comment='Start Time || 开始时间')
    end_time = db.Column(db.DateTime, comment='End Time || 结束时间')
    duration = db.Column(db.Integer, comment='Duration Seconds || 执行时长（秒）')
    pass_count = db.Column(db.Integer, default=0, comment='Pass Count || 通过步骤数')
    fail_count = db.Column(db.Integer, default=0, comment='Fail Count || 失败步骤数')
    total_steps = db.Column(db.Integer, default=0, comment='Total Steps || 总步骤数')
    log = db.Column(db.Text, comment='Detailed Log JSON || 详细日志JSON（每个步骤结果）')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, comment='Created At || 创建时间')
    
    def __repr__(self):
        return f'<Task {self.name}>'
