from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, login_required, current_user
from flask_cors import CORS
from models import db, User
from config import config
import logging
import os

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 创建Flask应用实例
def create_app(config_name=None):
    if config_name is None:
        config_name = os.environ.get('FLASK_CONFIG') or 'default'
    
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # 初始化扩展
    db.init_app(app)
    bcrypt = Bcrypt(app)
    login_manager = LoginManager(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please login to access this page.'
    login_manager.login_message_category = 'info'
    
    # 配置CORS
    CORS(app, origins=['http://localhost:5173'], supports_credentials=True)
    
    # 用户加载函数
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # 统一响应格式装饰器
    def response_decorator(func):
        def wrapper(*args, **kwargs):
            try:
                result = func(*args, **kwargs)
                # 如果已经是Response对象，直接返回
                if hasattr(result, 'status_code'):
                    return result
                # 否则包装成统一格式
                return jsonify({
                    'code': 0,
                    'msg': 'success',
                    'data': result
                })
            except Exception as e:
                logger.error(f'Error in {func.__name__}: {str(e)}', exc_info=True)
                return jsonify({
                    'code': 1,
                    'msg': str(e)
                }), 500
        wrapper.__name__ = func.__name__
        return wrapper
    
    # 注册蓝图
    from routes.auth import auth_bp
    from routes.project import project_bp
    from routes.env import env_bp
    from routes.api import api_bp
    from routes.test_case import test_case_bp
    from routes.step import step_bp
    from routes.task import task_bp
    
    # 使用传统的Flask蓝图注册
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(project_bp, url_prefix='/api/projects')
    app.register_blueprint(env_bp, url_prefix='/api')
    app.register_blueprint(api_bp, url_prefix='/api')
    app.register_blueprint(test_case_bp, url_prefix='/api')
    app.register_blueprint(step_bp, url_prefix='/api')
    app.register_blueprint(task_bp, url_prefix='/api')
    
    # 健康检查路由
    @app.route('/api/health', methods=['GET'])
    def health_check():
        return jsonify({
            'code': 0,
            'msg': 'success',
            'data': 'API Auto Test Platform is running'
        })

    # 提供swagger.json文件访问
    @app.route('/api/swagger.json', methods=['GET'])
    def swagger_json():
        with open('swagger.json', 'r') as f:
            return f.read()

    # 全局404处理
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            'code': 404,
            'msg': 'Resource not found'
        }), 404
    
    # 全局401处理
    @app.errorhandler(401)
    def unauthorized(error):
        return jsonify({
            'code': 401,
            'msg': 'Unauthorized access'
        }), 401
    
    # 创建数据库表
    with app.app_context():
        db.create_all()
    
    return app

# 主函数
if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5001, debug=app.config['DEBUG'])
