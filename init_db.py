#!/usr/bin/env python3
"""
数据库初始化脚本
用于创建数据库表、管理员用户和测试环境
"""

from flask import Flask
from flask_bcrypt import Bcrypt
from models import db, User, Project, Env
from config import config
import sys

# 创建Flask应用
app = Flask(__name__)
app.config.from_object(config['development'])

# 初始化扩展
db.init_app(app)
bcrypt = Bcrypt(app)

def init_db():
    """初始化数据库"""
    with app.app_context():
        print("Creating database tables...")
        # 创建所有表
        db.create_all()
        
        print("Creating admin user...")
        # 创建管理员用户
        admin_username = "admin"
        admin_email = "admin@example.com"
        admin_password = "admin123"
        
        existing_admin = User.query.filter_by(username=admin_username).first()
        if not existing_admin:
            admin = User(
                username=admin_username,
                email=admin_email,
                password_hash=bcrypt.generate_password_hash(admin_password).decode('utf-8'),
                nickname="Administrator",
                role="admin",
                is_active=True
            )
            db.session.add(admin)
            db.session.commit()
            print(f"Admin user created: {admin_username}/{admin_password}")
        else:
            print(f"Admin user {admin_username} already exists")
        
        print("Creating test project and environment...")
        # 创建测试项目
        test_project_name = "Test Project"
        existing_project = Project.query.filter_by(name=test_project_name).first()
        if not existing_project:
            project = Project(
                name=test_project_name,
                description="A test project for API automation testing"
            )
            db.session.add(project)
            db.session.commit()
            
            # 创建测试环境
            environments = [
                {
                    "name": "Development",
                    "base_url": "http://localhost:8000",
                    "description": "Development environment"
                },
                {
                    "name": "Staging",
                    "base_url": "http://staging.example.com",
                    "description": "Staging environment"
                },
                {
                    "name": "Production",
                    "base_url": "http://api.example.com",
                    "description": "Production environment"
                }
            ]
            
            for env_data in environments:
                env = Env(
                    project_id=project.id,
                    name=env_data["name"],
                    base_url=env_data["base_url"],
                    description=env_data["description"]
                )
                db.session.add(env)
            
            db.session.commit()
            print(f"Test project '{test_project_name}' and environments created")
        else:
            print(f"Test project '{test_project_name}' already exists")
        
        print("Database initialization completed!")

def drop_db():
    """删除所有数据库表"""
    with app.app_context():
        print("Dropping all database tables...")
        db.drop_all()
        print("All tables dropped!")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--drop":
        drop_db()
    else:
        init_db()
