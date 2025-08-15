"""
Unit tests for Task Manager API
"""

import pytest
import json
from app import create_app, db

@pytest.fixture
def app():
    """Create and configure a test app"""
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['JWT_SECRET_KEY'] = 'test-jwt-secret'
    
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()

@pytest.fixture
def client(app):
    """Create a test client"""
    return app.test_client()

@pytest.fixture
def auth_headers(client):
    """Create authenticated user and return auth headers"""
    # Register a test user
    user_data = {
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'password123'
    }
    client.post('/api/auth/register', 
                data=json.dumps(user_data),
                content_type='application/json')
    
    # Login and get token
    login_response = client.post('/api/auth/login',
                                data=json.dumps({
                                    'username': 'testuser',
                                    'password': 'password123'
                                }),
                                content_type='application/json')
    
    token = json.loads(login_response.data)['access_token']
    return {'Authorization': f'Bearer {token}'}

@pytest.fixture
def admin_headers(client):
    """Create admin user and return auth headers"""
    # Register an admin user
    admin_data = {
        'username': 'admin',
        'email': 'admin@example.com',
        'password': 'password123',
        'role': 'admin'
    }
    client.post('/api/auth/register', 
                data=json.dumps(admin_data),
                content_type='application/json')
    
    # Login and get token
    login_response = client.post('/api/auth/login',
                                data=json.dumps({
                                    'username': 'admin',
                                    'password': 'password123'
                                }),
                                content_type='application/json')
    
    token = json.loads(login_response.data)['access_token']
    return {'Authorization': f'Bearer {token}'}

class TestAuthentication:
    """Test authentication endpoints"""
    
    def test_register_success(self, client):
        """Test successful user registration"""
        user_data = {
            'username': 'newuser',
            'email': 'new@example.com',
            'password': 'password123'
        }
        
        response = client.post('/api/auth/register',
                              data=json.dumps(user_data),
                              content_type='application/json')
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['message'] == 'User registered successfully'
        assert data['user']['username'] == 'newuser'
        assert data['user']['role'] == 'user'
    
    def test_register_duplicate_username(self, client):
        """Test registration with duplicate username"""
        user_data = {
            'username': 'testuser',
            'email': 'test1@example.com',
            'password': 'password123'
        }
        
        # Register first user
        client.post('/api/auth/register',
                   data=json.dumps(user_data),
                   content_type='application/json')
        
        # Try to register with same username
        user_data['email'] = 'test2@example.com'
        response = client.post('/api/auth/register',
                              data=json.dumps(user_data),
                              content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'Username already exists' in data['error']
    
    def test_login_success(self, client):
        """Test successful login"""
        # Register user first
        user_data = {
            'username': 'loginuser',
            'email': 'login@example.com',
            'password': 'password123'
        }
        client.post('/api/auth/register',
                   data=json.dumps(user_data),
                   content_type='application/json')
        
        # Login
        login_data = {
            'username': 'loginuser',
            'password': 'password123'
        }
        response = client.post('/api/auth/login',
                              data=json.dumps(login_data),
                              content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['message'] == 'Login successful'
        assert 'access_token' in data
        assert data['user']['username'] == 'loginuser'
    
    def test_login_invalid_credentials(self, client):
        """Test login with invalid credentials"""
        login_data = {
            'username': 'nonexistent',
            'password': 'wrongpassword'
        }
        response = client.post('/api/auth/login',
                              data=json.dumps(login_data),
                              content_type='application/json')
        
        assert response.status_code == 401
        data = json.loads(response.data)
        assert 'Invalid credentials' in data['error']
    
    def test_get_profile(self, client, auth_headers):
        """Test getting user profile"""
        response = client.get('/api/auth/profile', headers=auth_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['user']['username'] == 'testuser'

class TestTasks:
    """Test task endpoints"""
    
    def test_create_task(self, client, auth_headers):
        """Test creating a new task"""
        task_data = {
            'title': 'Test Task',
            'description': 'This is a test task',
            'completed': False
        }
        
        response = client.post('/api/tasks',
                              data=json.dumps(task_data),
                              content_type='application/json',
                              headers=auth_headers)
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['message'] == 'Task created successfully'
        assert data['task']['title'] == 'Test Task'
        assert data['task']['completed'] == False
    
    def test_create_task_validation_error(self, client, auth_headers):
        """Test creating task with validation error"""
        task_data = {
            'title': '',  # Empty title should fail
            'description': 'This task has no title'
        }
        
        response = client.post('/api/tasks',
                              data=json.dumps(task_data),
                              content_type='application/json',
                              headers=auth_headers)
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'Validation failed' in data['error']
    
    def test_get_tasks(self, client, auth_headers):
        """Test getting all tasks"""
        # Create a test task first
        task_data = {
            'title': 'Get Tasks Test',
            'description': 'Test task for getting tasks'
        }
        client.post('/api/tasks',
                   data=json.dumps(task_data),
                   content_type='application/json',
                   headers=auth_headers)
        
        response = client.get('/api/tasks', headers=auth_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'tasks' in data
        assert 'pagination' in data
        assert len(data['tasks']) >= 1
        assert data['tasks'][0]['title'] == 'Get Tasks Test'
    
    def test_get_task_by_id(self, client, auth_headers):
        """Test getting a specific task by ID"""
        # Create a test task first
        task_data = {
            'title': 'Specific Task',
            'description': 'Task to retrieve by ID'
        }
        create_response = client.post('/api/tasks',
                                     data=json.dumps(task_data),
                                     content_type='application/json',
                                     headers=auth_headers)
        
        task_id = json.loads(create_response.data)['task']['id']
        
        response = client.get(f'/api/tasks/{task_id}', headers=auth_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['task']['title'] == 'Specific Task'
        assert data['task']['id'] == task_id
    
    def test_update_task(self, client, auth_headers):
        """Test updating a task"""
        # Create a test task first
        task_data = {
            'title': 'Original Title',
            'description': 'Original description',
            'completed': False
        }
        create_response = client.post('/api/tasks',
                                     data=json.dumps(task_data),
                                     content_type='application/json',
                                     headers=auth_headers)
        
        task_id = json.loads(create_response.data)['task']['id']
        
        # Update the task
        update_data = {
            'title': 'Updated Title',
            'completed': True
        }
        response = client.put(f'/api/tasks/{task_id}',
                             data=json.dumps(update_data),
                             content_type='application/json',
                             headers=auth_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['message'] == 'Task updated successfully'
        assert data['task']['title'] == 'Updated Title'
        assert data['task']['completed'] == True
    
    def test_delete_task(self, client, auth_headers):
        """Test deleting a task"""
        # Create a test task first
        task_data = {
            'title': 'Task to Delete',
            'description': 'This task will be deleted'
        }
        create_response = client.post('/api/tasks',
                                     data=json.dumps(task_data),
                                     content_type='application/json',
                                     headers=auth_headers)
        
        task_id = json.loads(create_response.data)['task']['id']
        
        # Delete the task
        response = client.delete(f'/api/tasks/{task_id}', headers=auth_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['message'] == 'Task deleted successfully'
        
        # Verify task is deleted
        get_response = client.get(f'/api/tasks/{task_id}', headers=auth_headers)
        assert get_response.status_code == 404
    
    def test_unauthorized_access(self, client):
        """Test accessing tasks without authentication"""
        response = client.get('/api/tasks')
        assert response.status_code == 422  # JWT missing
    
    def test_task_filtering(self, client, auth_headers):
        """Test task filtering by completion status"""
        # Create completed and incomplete tasks
        completed_task = {
            'title': 'Completed Task',
            'completed': True
        }
        incomplete_task = {
            'title': 'Incomplete Task',
            'completed': False
        }
        
        client.post('/api/tasks',
                   data=json.dumps(completed_task),
                   content_type='application/json',
                   headers=auth_headers)
        
        client.post('/api/tasks',
                   data=json.dumps(incomplete_task),
                   content_type='application/json',
                   headers=auth_headers)
        
        # Filter for completed tasks
        response = client.get('/api/tasks?completed=true', headers=auth_headers)
        data = json.loads(response.data)
        
        assert response.status_code == 200
        assert all(task['completed'] for task in data['tasks'])
    
    def test_task_search(self, client, auth_headers):
        """Test task search functionality"""
        # Create tasks with different titles
        task1 = {'title': 'Python Programming', 'description': 'Learn Flask'}
        task2 = {'title': 'JavaScript Development', 'description': 'Learn React'}
        
        client.post('/api/tasks', data=json.dumps(task1),
                   content_type='application/json', headers=auth_headers)
        client.post('/api/tasks', data=json.dumps(task2),
                   content_type='application/json', headers=auth_headers)
        
        # Search for Python
        response = client.get('/api/tasks?search=Python', headers=auth_headers)
        data = json.loads(response.data)
        
        assert response.status_code == 200
        assert len(data['tasks']) >= 1
        assert any('Python' in task['title'] for task in data['tasks'])

class TestPermissions:
    """Test user permissions and roles"""
    
    def test_user_can_only_see_own_tasks(self, client, auth_headers):
        """Test that regular users can only see their own tasks"""
        # Create another user
        user2_data = {
            'username': 'user2',
            'email': 'user2@example.com',
            'password': 'password123'
        }
        client.post('/api/auth/register',
                   data=json.dumps(user2_data),
                   content_type='application/json')
        
        # Login as user2 and create a task
        login_response = client.post('/api/auth/login',
                                    data=json.dumps({
                                        'username': 'user2',
                                        'password': 'password123'
                                    }),
                                    content_type='application/json')
        
        user2_token = json.loads(login_response.data)['access_token']
        user2_headers = {'Authorization': f'Bearer {user2_token}'}
        
        # Create task as user2
        task_data = {'title': 'User2 Task', 'description': 'Private task'}
        client.post('/api/tasks',
                   data=json.dumps(task_data),
                   content_type='application/json',
                   headers=user2_headers)
        
        # Check that user1 cannot see user2's task
        response = client.get('/api/tasks', headers=auth_headers)
        data = json.loads(response.data)
        
        assert response.status_code == 200
        # Should not contain user2's task
        assert not any(task['title'] == 'User2 Task' for task in data['tasks'])
    
    def test_admin_can_see_all_tasks(self, client, admin_headers, auth_headers):
        """Test that admin users can see all tasks"""
        # Create task as regular user
        task_data = {'title': 'Regular User Task', 'description': 'Task by regular user'}
        client.post('/api/tasks',
                   data=json.dumps(task_data),
                   content_type='application/json',
                   headers=auth_headers)
        
        # Admin should see all tasks
        response = client.get('/api/tasks', headers=admin_headers)
        data = json.loads(response.data)
        
        assert response.status_code == 200
        # Should contain tasks from all users
        assert any(task['title'] == 'Regular User Task' for task in data['tasks'])

if __name__ == '__main__':
    pytest.main(['-v', __file__])
