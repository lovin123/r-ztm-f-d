"""
Test configuration and fixtures for the Task Manager API tests.
"""
import os
import tempfile
import pytest
from app import create_app, db as _db
from models import User, Task, UserRole

# Test configuration
TEST_DB = 'test.db'
TEST_DB_PATH = os.path.join(tempfile.gettempdir(), TEST_DB)
TEST_DATABASE_URI = f'sqlite:///{TEST_DB_PATH}'

@pytest.fixture(scope='session')
def app():
    """Create and configure a new app instance for testing."""
    # Create a temporary file to isolate the database for each test
    app = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': TEST_DATABASE_URI,
        'SECRET_KEY': 'test-secret-key',
        'JWT_SECRET_KEY': 'test-jwt-secret',
        'SQLALCHEMY_TRACK_MODIFICATIONS': False
    })

    # Create the database and load test data
    with app.app_context():
        _db.create_all()
        
        # Create test users
        admin_user = User(
            username='admin',
            email='admin@example.com',
            role=UserRole.ADMIN
        )
        admin_user.set_password('admin123')
        
        regular_user = User(
            username='testuser',
            email='user@example.com',
            role=UserRole.USER
        )
        regular_user.set_password('test123')
        
        _db.session.add(admin_user)
        _db.session.add(regular_user)
        _db.session.commit()
        
        # Create some test tasks
        tasks = [
            Task(
                title=f'Task {i}',
                description=f'Test task {i}',
                completed=(i % 2 == 0),
                user_id=regular_user.id
            ) for i in range(1, 11)
        ]
        _db.session.add_all(tasks)
        _db.session.commit()
    
    yield app
    
    # Clean up the test database after tests complete
    with app.app_context():
        _db.drop_all()
    
    # Remove the test database file
    try:
        os.unlink(TEST_DB_PATH)
    except OSError:
        pass

@pytest.fixture(scope='session')
def db(app):
    """Get the database object for testing."""
    with app.app_context():
        yield _db

@pytest.fixture(scope='function')
def client(app):
    """A test client for the app."""
    return app.test_client()

@pytest.fixture(scope='function')
def runner(app):
    """A test runner for the app's Click commands."""
    return app.test_cli_runner()

@pytest.fixture(scope='function')
def auth_tokens(client):
    """Get authentication tokens for test users."""
    # Login as admin
    admin_response = client.post('/api/auth/login', json={
        'username': 'admin',
        'password': 'admin123'
    })
    assert admin_response.status_code == 200, "Admin login failed"
    admin_token = admin_response.json.get('access_token')
    assert admin_token is not None, "No access token in admin login response"
    
    # Login as regular user
    user_response = client.post('/api/auth/login', json={
        'username': 'testuser',
        'password': 'test123'
    })
    assert user_response.status_code == 200, "User login failed"
    user_token = user_response.json.get('access_token')
    assert user_token is not None, "No access token in user login response"
    
    return {
        'admin': f'Bearer {admin_token}',
        'user': f'Bearer {user_token}'
    }
