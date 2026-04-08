from datetime import datetime
from typing import List, Optional
from puppy.database import get_session, TodoItem


class TodoService:
    def __init__(self, user_id: int = 1):
        self.user_id = user_id
    
    def add_todo(self, title: str, description: str = None, 
                 priority: int = 1, due_date: datetime = None,
                 is_completed: bool = False) -> TodoItem:
        session = get_session()
        try:
            todo = TodoItem(
                user_id=self.user_id,
                title=title,
                description=description,
                priority=priority,
                due_date=due_date,
                is_completed=is_completed
            )
            session.add(todo)
            session.commit()
            session.refresh(todo)
            return todo
        finally:
            session.close()
    
    def get_all_todos(self, completed: bool = False) -> List[TodoItem]:
        session = get_session()
        try:
            todos = session.query(TodoItem).filter(
                TodoItem.user_id == self.user_id,
                TodoItem.is_completed == completed
            ).order_by(TodoItem.created_at.desc()).all()
            return todos
        finally:
            session.close()
    
    def get_todo_by_id(self, todo_id: int) -> Optional[TodoItem]:
        session = get_session()
        try:
            return session.query(TodoItem).filter(
                TodoItem.id == todo_id,
                TodoItem.user_id == self.user_id
            ).first()
        finally:
            session.close()
    
    def update_todo(self, todo_id: int, **kwargs) -> Optional[TodoItem]:
        session = get_session()
        try:
            todo = session.query(TodoItem).filter(
                TodoItem.id == todo_id,
                TodoItem.user_id == self.user_id
            ).first()
            if todo:
                for key, value in kwargs.items():
                    if hasattr(todo, key):
                        setattr(todo, key, value)
                session.commit()
                session.refresh(todo)
            return todo
        finally:
            session.close()
    
    def complete_todo(self, todo_id: int) -> Optional[TodoItem]:
        session = get_session()
        try:
            todo = session.query(TodoItem).filter(
                TodoItem.id == todo_id,
                TodoItem.user_id == self.user_id
            ).first()
            if todo:
                todo.is_completed = True
                todo.completed_at = datetime.now()
                session.commit()
                session.refresh(todo)
            return todo
        finally:
            session.close()
    
    def uncomplete_todo(self, todo_id: int) -> Optional[TodoItem]:
        session = get_session()
        try:
            todo = session.query(TodoItem).filter(
                TodoItem.id == todo_id,
                TodoItem.user_id == self.user_id
            ).first()
            if todo:
                todo.is_completed = False
                todo.completed_at = None
                session.commit()
                session.refresh(todo)
            return todo
        finally:
            session.close()
    
    def delete_todo(self, todo_id: int) -> bool:
        session = get_session()
        try:
            todo = session.query(TodoItem).filter(
                TodoItem.id == todo_id,
                TodoItem.user_id == self.user_id
            ).first()
            if todo:
                session.delete(todo)
                session.commit()
                return True
            return False
        finally:
            session.close()
    
    def get_overdue_todos(self) -> List[TodoItem]:
        session = get_session()
        try:
            now = datetime.now()
            todos = session.query(TodoItem).filter(
                TodoItem.user_id == self.user_id,
                TodoItem.is_completed == False,
                TodoItem.due_date < now
            ).all()
            return todos
        finally:
            session.close()
    
    def get_todos_by_priority(self, priority: int) -> List[TodoItem]:
        session = get_session()
        try:
            todos = session.query(TodoItem).filter(
                TodoItem.user_id == self.user_id,
                TodoItem.is_completed == False,
                TodoItem.priority == priority
            ).order_by(TodoItem.created_at.desc()).all()
            return todos
        finally:
            session.close()
    
    def get_statistics(self) -> dict:
        session = get_session()
        try:
            total = session.query(TodoItem).filter(
                TodoItem.user_id == self.user_id
            ).count()
            completed = session.query(TodoItem).filter(
                TodoItem.user_id == self.user_id,
                TodoItem.is_completed == True
            ).count()
            incomplete = total - completed
            return {
                'total': total,
                'completed': completed,
                'incomplete': incomplete
            }
        finally:
            session.close()
    
    def get_incomplete_todos_for_display(self, limit: int = 5) -> List[dict]:
        session = get_session()
        try:
            todos = session.query(TodoItem).filter(
                TodoItem.user_id == self.user_id,
                TodoItem.is_completed == False
            ).order_by(TodoItem.priority.desc(), TodoItem.due_date.asc()).limit(limit).all()
            
            result = []
            for todo in todos:
                result.append({
                    'id': todo.id,
                    'title': todo.title,
                    'priority': todo.priority,
                    'priority_label': todo.priority_label,
                    'due_date': todo.due_date
                })
            return result
        finally:
            session.close()
