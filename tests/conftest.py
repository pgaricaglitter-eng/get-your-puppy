import os
import sys
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture(autouse=True)
def reset_database():
    """每个测试前重置数据库状态"""
    import puppy.database as db
    db._engine = None
    db._SessionLocal = None
    db._initialized = False
    if 'PUPPY_DB_PATH' in os.environ:
        del os.environ['PUPPY_DB_PATH']
    yield
    db._engine = None
    db._SessionLocal = None
    db._initialized = False
    if 'PUPPY_DB_PATH' in os.environ:
        del os.environ['PUPPY_DB_PATH']
