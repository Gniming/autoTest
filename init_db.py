from flask import Flask
from sqlalchemy import text
from models import db

def create_app():
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:123456@localhost:3306/api_auto_test?charset=utf8mb4'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db.init_app(app)
    return app

def init_db():
    app = create_app()
    with app.app_context():
        try:
            db.session.execute(text('ALTER TABLE user ADD COLUMN creator_id INT COMMENT "Creator ID || 创建者ID"'))
        except Exception as e:
            print(f'user table already has creator_id or error: {e}')
        
        try:
            db.session.execute(text('ALTER TABLE project ADD COLUMN creator_id INT COMMENT "Creator ID || 创建者ID"'))
        except Exception as e:
            print(f'project table already has creator_id or error: {e}')
        
        try:
            db.session.execute(text('ALTER TABLE env ADD COLUMN creator_id INT COMMENT "Creator ID || 创建者ID"'))
        except Exception as e:
            print(f'env table already has creator_id or error: {e}')
        
        try:
            db.session.execute(text('ALTER TABLE env ADD COLUMN project_id INT COMMENT "Project ID || 项目ID"'))
        except Exception as e:
            print(f'env table already has project_id or error: {e}')
        
        try:
            db.session.execute(text('ALTER TABLE api ADD COLUMN creator_id INT COMMENT "Creator ID || 创建者ID"'))
        except Exception as e:
            print(f'api table already has creator_id or error: {e}')
        
        try:
            db.session.execute(text('ALTER TABLE test_case ADD COLUMN api_id INT COMMENT "API ID || 接口ID"'))
        except Exception as e:
            print(f'test_case table already has api_id or error: {e}')
        
        try:
            db.session.execute(text('ALTER TABLE test_case ADD COLUMN creator_id INT COMMENT "Creator ID || 创建者ID"'))
        except Exception as e:
            print(f'test_case table already has creator_id or error: {e}')
        
        try:
            db.session.execute(text('ALTER TABLE case_step ADD COLUMN creator_id INT COMMENT "Creator ID || 创建者ID"'))
        except Exception as e:
            print(f'case_step table already has creator_id or error: {e}')
        
        try:
            db.session.execute(text('ALTER TABLE case_step ADD COLUMN api_id INT COMMENT "API ID || 关联的API ID"'))
        except Exception as e:
            print(f'case_step table already has api_id or error: {e}')
        
        try:
            db.session.execute(text('ALTER TABLE task ADD COLUMN creator_id INT COMMENT "Creator ID || 创建者ID"'))
        except Exception as e:
            print(f'task table already has creator_id or error: {e}')
        
        try:
            db.session.execute(text('ALTER TABLE request_data ADD COLUMN creator_id INT COMMENT "Creator ID || 创建者ID"'))
        except Exception as e:
            print(f'request_data table already has creator_id or error: {e}')
        
        try:
            db.session.execute(text('ALTER TABLE extract ADD COLUMN creator_id INT COMMENT "Creator ID || 创建者ID"'))
        except Exception as e:
            print(f'extract table already has creator_id or error: {e}')
        
        try:
            db.session.execute(text('ALTER TABLE assert_rule ADD COLUMN creator_id INT COMMENT "Creator ID || 创建者ID"'))
        except Exception as e:
            print(f'assert_rule table already has creator_id or error: {e}')
        
        try:
            db.session.execute(text('ALTER TABLE request_data DROP COLUMN env_id'))
        except Exception as e:
            print(f'request_data table env_id already removed or error: {e}')
        
        try:
            db.session.execute(text('ALTER TABLE extract DROP COLUMN env_id'))
        except Exception as e:
            print(f'extract table env_id already removed or error: {e}')
        
        try:
            db.session.execute(text('ALTER TABLE assert_rule DROP COLUMN env_id'))
        except Exception as e:
            print(f'assert_rule table env_id already removed or error: {e}')
        
        db.session.commit()
        print('Database updated successfully!')

if __name__ == '__main__':
    init_db()
