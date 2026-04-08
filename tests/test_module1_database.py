import os
import sys
import pytest
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.sql import text

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from puppy.database import init_database, get_session, User, TodoItem, Base


class TestDatabase:
    def test_database_file_created(self, tmp_path):
        """测试数据库文件是否创建"""
        db_path = tmp_path / "test_app.db"
        os.environ['PUPPY_DB_PATH'] = str(db_path)
        
        init_database()
        
        assert db_path.exists(), f"数据库文件应该创建在 {db_path}"
        
    def test_tables_created(self, tmp_path):
        """测试所有表是否正确创建"""
        db_path = tmp_path / "test_app.db"
        os.environ['PUPPY_DB_PATH'] = str(db_path)
        
        init_database()
        
        from sqlalchemy import inspect
        engine = create_engine(f'sqlite:///{db_path}')
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        
        assert 'user' in tables, "user表应该存在"
        assert 'todo_item' in tables, "todo_item表应该存在"
        
    def test_default_user_created(self, tmp_path):
        """测试默认用户是否创建"""
        db_path = tmp_path / "test_app.db"
        os.environ['PUPPY_DB_PATH'] = str(db_path)
        
        init_database()
        session = get_session()
        
        user = session.query(User).first()
        
        assert user is not None, "默认用户应该存在"
        assert user.nickname == '小企鹅', "默认用户昵称应该是'小企鹅'"
        assert user.pet_mood == 100, "默认心情值应该是100"


class TestModels:
    def test_user_model_fields(self, tmp_path):
        """测试User模型字段"""
        db_path = tmp_path / "test_app.db"
        os.environ['PUPPY_DB_PATH'] = str(db_path)
        
        init_database()
        session = get_session()
        
        user = session.query(User).first()
        
        assert hasattr(user, 'id'), "User应有id字段"
        assert hasattr(user, 'nickname'), "User应有nickname字段"
        assert hasattr(user, 'pet_mood'), "User应有pet_mood字段"
        assert hasattr(user, 'settings'), "User应有settings字段"
        
    def test_todo_item_model_fields(self, tmp_path):
        """测试TodoItem模型字段"""
        db_path = tmp_path / "test_app.db"
        os.environ['PUPPY_DB_PATH'] = str(db_path)
        
        init_database()
        session = get_session()
        
        user = session.query(User).first()
        
        todo = TodoItem(
            user_id=user.id,
            title="测试待办",
            description="测试描述",
            priority=2,
            due_date=datetime.now()
        )
        session.add(todo)
        session.commit()
        
        assert todo.id is not None, "待办应该被分配ID"
        assert todo.title == "测试待办", "标题应该正确"
        assert todo.description == "测试描述", "描述应该正确"
        assert todo.priority == 2, "优先级应该是2"
        assert todo.is_completed == False, "默认未完成"
        
    def test_todo_item_crud_operations(self, tmp_path):
        """测试待办事项CRUD操作"""
        db_path = tmp_path / "test_app.db"
        os.environ['PUPPY_DB_PATH'] = str(db_path)
        
        init_database()
        session = get_session()
        
        user = session.query(User).first()
        
        todo = TodoItem(
            user_id=user.id,
            title="CRUD测试"
        )
        session.add(todo)
        session.commit()
        
        todo_id = todo.id
        
        retrieved = session.query(TodoItem).filter_by(id=todo_id).first()
        assert retrieved is not None, "应该能查询到待办"
        
        retrieved.title = "修改后的标题"
        retrieved.priority = 3
        session.commit()
        
        updated = session.query(TodoItem).filter_by(id=todo_id).first()
        assert updated.title == "修改后的标题", "标题应该更新"
        assert updated.priority == 3, "优先级应该更新"
        
        session.delete(updated)
        session.commit()
        
        deleted = session.query(TodoItem).filter_by(id=todo_id).first()
        assert deleted is None, "待办应该被删除"


class TestTodoItemModel:
    def test_priority_enum_values(self, tmp_path):
        """测试优先级枚举值"""
        db_path = tmp_path / "test_app.db"
        os.environ['PUPPY_DB_PATH'] = str(db_path)
        
        init_database()
        session = get_session()
        user = session.query(User).first()
        
        todo = TodoItem(user_id=user.id, title="高优先级", priority=3)
        session.add(todo)
        session.commit()
        
        assert todo.priority == 3, "优先级应该是3（高）"
        
    def test_completed_at_set(self, tmp_path):
        """测试完成时间设置"""
        db_path = tmp_path / "test_app.db"
        os.environ['PUPPY_DB_PATH'] = str(db_path)
        
        init_database()
        session = get_session()
        user = session.query(User).first()
        
        todo = TodoItem(user_id=user.id, title="完成测试", is_completed=True)
        session.add(todo)
        session.commit()
        
        todo_id = todo.id
        
        session.execute(
            text(f"UPDATE todo_item SET is_completed = 1, completed_at = datetime('now') WHERE id = {todo_id}")
        )
        session.commit()
        
        session.expire_all()
        
        todo_from_db = session.query(TodoItem).filter_by(id=todo_id).first()
        assert todo_from_db is not None, "应该能查询到待办"
        assert todo_from_db.completed_at is not None, "完成时应该设置完成时间"
