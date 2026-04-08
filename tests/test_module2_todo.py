import os
import sys
import pytest
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from puppy.database import init_database, get_session, User, TodoItem
from puppy.services.todo_service import TodoService


class TestTodoService:
    def test_add_todo_with_all_fields(self, tmp_path):
        """测试添加带所有字段的待办"""
        db_path = tmp_path / "test_app.db"
        os.environ['PUPPY_DB_PATH'] = str(db_path)
        
        init_database()
        service = TodoService()
        
        due_date = datetime.now() + timedelta(days=7)
        todo = service.add_todo(
            title="完整待办",
            description="这是一个完整的待办事项",
            priority=2,
            due_date=due_date
        )
        
        assert todo is not None
        assert todo.id is not None
        assert todo.title == "完整待办"
        assert todo.description == "这是一个完整的待办事项"
        assert todo.priority == 2
        assert todo.is_completed == False
        
    def test_add_todo_with_minimal_fields(self, tmp_path):
        """测试添加只带必填字段的待办"""
        db_path = tmp_path / "test_app.db"
        os.environ['PUPPY_DB_PATH'] = str(db_path)
        
        init_database()
        service = TodoService()
        
        todo = service.add_todo(title="简单待办")
        
        assert todo is not None
        assert todo.title == "简单待办"
        assert todo.description is None
        assert todo.priority == 1
        assert todo.due_date is None
        
    def test_get_all_incomplete_todos(self, tmp_path):
        """测试获取所有未完成待办"""
        db_path = tmp_path / "test_app.db"
        os.environ['PUPPY_DB_PATH'] = str(db_path)
        
        init_database()
        service = TodoService()
        
        service.add_todo(title="待办1")
        service.add_todo(title="待办2")
        service.add_todo(title="已完成", is_completed=True)
        
        todos = service.get_all_todos(completed=False)
        
        assert len(todos) == 2
        assert all(not t.is_completed for t in todos)
        
    def test_get_all_complete_todos(self, tmp_path):
        """测试获取所有已完成待办"""
        db_path = tmp_path / "test_app.db"
        os.environ['PUPPY_DB_PATH'] = str(db_path)
        
        init_database()
        service = TodoService()
        
        service.add_todo(title="未完成1")
        service.add_todo(title="已完成1", is_completed=True)
        service.add_todo(title="已完成2", is_completed=True)
        
        todos = service.get_all_todos(completed=True)
        
        assert len(todos) == 2
        assert all(t.is_completed for t in todos)
        
    def test_update_todo_priority(self, tmp_path):
        """测试更新待办优先级"""
        db_path = tmp_path / "test_app.db"
        os.environ['PUPPY_DB_PATH'] = str(db_path)
        
        init_database()
        service = TodoService()
        
        todo = service.add_todo(title="优先级测试")
        todo_id = todo.id
        
        updated = service.update_todo(todo_id, priority=3)
        
        assert updated.priority == 3
        
    def test_complete_todo(self, tmp_path):
        """测试标记待办完成"""
        db_path = tmp_path / "test_app.db"
        os.environ['PUPPY_DB_PATH'] = str(db_path)
        
        init_database()
        service = TodoService()
        
        todo = service.add_todo(title="完成测试")
        todo_id = todo.id
        
        completed = service.complete_todo(todo_id)
        
        assert completed.is_completed == True
        assert completed.completed_at is not None
        
    def test_uncomplete_todo(self, tmp_path):
        """测试标记待办未完成"""
        db_path = tmp_path / "test_app.db"
        os.environ['PUPPY_DB_PATH'] = str(db_path)
        
        init_database()
        service = TodoService()
        
        todo = service.add_todo(title="取消完成测试", is_completed=True)
        todo_id = todo.id
        
        uncomplete = service.uncomplete_todo(todo_id)
        
        assert uncomplete.is_completed == False
        assert uncomplete.completed_at is None
        
    def test_delete_todo(self, tmp_path):
        """测试删除待办"""
        db_path = tmp_path / "test_app.db"
        os.environ['PUPPY_DB_PATH'] = str(db_path)
        
        init_database()
        service = TodoService()
        
        todo = service.add_todo(title="待删除")
        todo_id = todo.id
        
        result = service.delete_todo(todo_id)
        
        assert result == True
        
        deleted = service.get_todo_by_id(todo_id)
        assert deleted is None
        
    def test_get_overdue_todos(self, tmp_path):
        """测试获取逾期待办"""
        db_path = tmp_path / "test_app.db"
        os.environ['PUPPY_DB_PATH'] = str(db_path)
        
        init_database()
        service = TodoService()
        
        service.add_todo(title="未过期", due_date=datetime.now() + timedelta(days=1))
        service.add_todo(title="已过期", due_date=datetime.now() - timedelta(days=1))
        
        overdue = service.get_overdue_todos()
        
        assert len(overdue) == 1
        assert overdue[0].title == "已过期"
        
    def test_get_todo_by_id(self, tmp_path):
        """测试根据ID获取待办"""
        db_path = tmp_path / "test_app.db"
        os.environ['PUPPY_DB_PATH'] = str(db_path)
        
        init_database()
        service = TodoService()
        
        todo = service.add_todo(title="查找测试")
        
        found = service.get_todo_by_id(todo.id)
        
        assert found is not None
        assert found.title == "查找测试"
        
    def test_get_todos_by_priority(self, tmp_path):
        """测试按优先级筛选待办"""
        db_path = tmp_path / "test_app.db"
        os.environ['PUPPY_DB_PATH'] = str(db_path)
        
        init_database()
        service = TodoService()
        
        service.add_todo(title="高优先", priority=3)
        service.add_todo(title="中优先", priority=2)
        service.add_todo(title="低优先", priority=1)
        
        high_priority = service.get_todos_by_priority(3)
        
        assert len(high_priority) == 1
        assert high_priority[0].priority == 3
        
    def test_todo_str_representation(self, tmp_path):
        """测试待办字符串表示"""
        db_path = tmp_path / "test_app.db"
        os.environ['PUPPY_DB_PATH'] = str(db_path)
        
        init_database()
        service = TodoService()
        
        todo = service.add_todo(title="字符串测试", priority=2)
        
        str_repr = str(todo)
        assert "字符串测试" in str_repr
        
    def test_get_statistics(self, tmp_path):
        """测试获取统计信息"""
        db_path = tmp_path / "test_app.db"
        os.environ['PUPPY_DB_PATH'] = str(db_path)
        
        init_database()
        service = TodoService()
        
        service.add_todo(title="完成1", is_completed=True)
        service.add_todo(title="完成2", is_completed=True)
        service.add_todo(title="未完成1")
        service.add_todo(title="未完成2")
        
        stats = service.get_statistics()
        
        assert stats['total'] == 4
        assert stats['completed'] == 2
        assert stats['incomplete'] == 2
