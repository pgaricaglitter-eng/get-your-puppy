import os
import json
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Text, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

Base = declarative_base()

DATABASE_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'app.db')


def get_db_path():
    return os.environ.get('PUPPY_DB_PATH', DATABASE_PATH)


class User(Base):
    __tablename__ = 'user'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    nickname = Column(String(50), default='小企鹅')
    avatar = Column(String(255), nullable=True)
    pet_mood = Column(Integer, default=100)
    settings = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    todos = relationship('TodoItem', back_populates='user', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f"<User(id={self.id}, nickname='{self.nickname}', mood={self.pet_mood})>"


class TodoItem(Base):
    __tablename__ = 'todo_item'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('user.id', ondelete='CASCADE'), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    priority = Column(Integer, default=1)
    due_date = Column(DateTime, nullable=True)
    is_completed = Column(Boolean, default=False)
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    user = relationship('User', back_populates='todos')
    
    def __repr__(self):
        return f"<TodoItem(id={self.id}, title='{self.title}', completed={self.is_completed})>"
    
    def __str__(self):
        status = "✓" if self.is_completed else "○"
        priority_label = {1: "低", 2: "中", 3: "高"}.get(self.priority, "低")
        return f"{status} [{priority_label}] {self.title}"
    
    @property
    def priority_label(self):
        return {1: "低", 2: "中", 3: "高"}.get(self.priority, "低")


_engine = None
_SessionLocal = None
_initialized = False
_listeners_attached = False


def get_engine():
    global _engine, _initialized
    db_path = get_db_path()
    if _engine is None or not _initialized:
        db_dir = os.path.dirname(db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir)
        _engine = create_engine(f'sqlite:///{db_path}', echo=False)
        _initialized = True
    return _engine


def get_session_factory():
    global _SessionLocal
    if _SessionLocal is None:
        _SessionLocal = sessionmaker(bind=get_engine())
    return _SessionLocal


def get_session():
    return get_session_factory()()


def set_completed_at(mapper, connection, target):
    if target.is_completed and target.completed_at is None:
        target.completed_at = datetime.now()


def init_database():
    global _initialized, _listeners_attached
    _initialized = False
    engine = get_engine()
    Base.metadata.create_all(engine)
    
    if not _listeners_attached:
        from sqlalchemy import event
        event.listen(TodoItem, 'after_insert', set_completed_at)
        event.listen(TodoItem, 'after_update', set_completed_at)
        _listeners_attached = True
    
    session = get_session()
    try:
        user = session.query(User).first()
        if user is None:
            default_settings = {
                "reminder_minutes_before": 15,
                "sound_enabled": True,
                "auto_start": False,
                "window_opacity": 1.0,
                "pet_mood": 100,
                "theme": "light"
            }
            user = User(
                nickname='小企鹅',
                pet_mood=100,
                settings=json.dumps(default_settings)
            )
            session.add(user)
            session.commit()
    finally:
        session.close()
    
    return engine
