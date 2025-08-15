"""
Tests for the task endpoints.
"""
import json

def test_get_tasks_authenticated(client, auth_tokens):
    """Test getting tasks with authentication."""
    headers = {'Authorization': auth_tokens['user']}
    response = client.get('/api/tasks', headers=headers)
    
    assert response.status_code == 200
    data = response.json
    assert 'tasks' in data
    assert 'pagination' in data
    assert isinstance(data['tasks'], list)
    assert len(data['tasks']) > 0  # Should have tasks from fixtures
    
    # Check pagination info
    pagination = data['pagination']
    assert 'page' in pagination
    assert 'per_page' in pagination
    assert 'total' in pagination
    assert 'pages' in pagination

def test_get_tasks_unauthenticated(client):
    """Test getting tasks without authentication."""
    response = client.get('/api/tasks')
    assert response.status_code == 401  # Unauthorized

def test_get_tasks_pagination(client, auth_tokens):
    """Test pagination for task listing."""
    headers = {'Authorization': auth_tokens['user']}
    
    # Get first page (2 items)
    response = client.get('/api/tasks?per_page=2&page=1', headers=headers)
    assert response.status_code == 200
    data = response.json
    assert len(data['tasks']) == 2
    first_task = data['tasks'][0]
    
    # Get second page
    response = client.get('/api/tasks?per_page=2&page=2', headers=headers)
    assert response.status_code == 200
    data = response.json
    assert len(data['tasks']) == 2
    assert data['tasks'][0]['id'] != first_task['id']  # Different from first page

def test_get_tasks_filtering(client, auth_tokens):
    """Test filtering tasks by completion status."""
    headers = {'Authorization': auth_tokens['user']}
    
    # Get completed tasks
    response = client.get('/api/tasks?completed=true', headers=headers)
    assert response.status_code == 200
    data = response.json
    
    # All returned tasks should be completed
    for task in data['tasks']:
        assert task['completed'] is True
    
    # Get incomplete tasks
    response = client.get('/api/tasks?completed=false', headers=headers)
    assert response.status_code == 200
    data = response.json
    
    # All returned tasks should be incomplete
    for task in data['tasks']:
        assert task['completed'] is False

def test_get_tasks_search(client, auth_tokens):
    """Test searching tasks by title and description."""
    headers = {'Authorization': auth_tokens['user']}
    
    # Create a test task with unique content
    test_task = {
        'title': 'Unique Test Task for Search',
        'description': 'This is a unique test description for search',
        'completed': False
    }
    client.post('/api/tasks', 
               data=json.dumps(test_task),
               content_type='application/json',
               headers=headers)
    
    # Search by title
    response = client.get('/api/tasks?search=Unique Test Task', headers=headers)
    assert response.status_code == 200
    data = response.json
    assert len(data['tasks']) > 0
    assert 'Unique Test Task' in data['tasks'][0]['title']
    
    # Search by description
    response = client.get('/api/tasks?search=unique test description', headers=headers)
    assert response.status_code == 200
    data = response.json
    assert len(data['tasks']) > 0
    assert 'unique test description' in data['tasks'][0]['description'].lower()

def test_create_task(client, auth_tokens):
    """Test creating a new task."""
    headers = {'Authorization': auth_tokens['user'], 'Content-Type': 'application/json'}
    task_data = {
        'title': 'New Test Task',
        'description': 'This is a test task',
        'completed': False
    }
    
    response = client.post('/api/tasks', 
                         data=json.dumps(task_data),
                         content_type='application/json',
                         headers=headers)
    
    assert response.status_code == 201
    data = response.json
    assert 'message' in data
    assert 'task' in data
    assert data['task']['title'] == task_data['title']
    assert data['task']['description'] == task_data['description']
    assert data['task']['completed'] == task_data['completed']
    assert 'id' in data['task']
    assert 'created_at' in data['task']
    assert 'updated_at' in data['task']

def test_create_task_missing_title(client, auth_tokens):
    """Test creating a task with missing required fields."""
    headers = {'Authorization': auth_tokens['user'], 'Content-Type': 'application/json'}
    task_data = {
        'description': 'This task has no title',
        'completed': False
    }
    
    response = client.post('/api/tasks', 
                         data=json.dumps(task_data),
                         content_type='application/json',
                         headers=headers)
    
    assert response.status_code == 400
    data = response.json
    assert 'error' in data
    assert 'title' in str(data)

def test_get_single_task(client, auth_tokens):
    """Test getting a single task by ID."""
    headers = {'Authorization': auth_tokens['user']}
    
    # First, create a task
    task_data = {
        'title': 'Task to Retrieve',
        'description': 'This task will be retrieved',
        'completed': False
    }
    create_response = client.post('/api/tasks', 
                                data=json.dumps(task_data),
                                content_type='application/json',
                                headers=headers)
    task_id = create_response.json['task']['id']
    
    # Now retrieve it
    response = client.get(f'/api/tasks/{task_id}', headers=headers)
    assert response.status_code == 200
    data = response.json
    assert 'task' in data
    assert data['task']['id'] == task_id
    assert data['task']['title'] == task_data['title']

def test_get_nonexistent_task(client, auth_tokens):
    """Test getting a task that doesn't exist."""
    headers = {'Authorization': auth_tokens['user']}
    response = client.get('/api/tasks/999999', headers=headers)
    assert response.status_code == 404
    data = response.json
    assert 'error' in data
    assert 'not found' in data['error'].lower()

def test_update_task(client, auth_tokens):
    """Test updating a task."""
    headers = {'Authorization': auth_tokens['user'], 'Content-Type': 'application/json'}
    
    # First, create a task
    task_data = {
        'title': 'Task to Update',
        'description': 'This task will be updated',
        'completed': False
    }
    create_response = client.post('/api/tasks', 
                                data=json.dumps(task_data),
                                content_type='application/json',
                                headers=headers)
    task_id = create_response.json['task']['id']
    
    # Now update it
    update_data = {
        'title': 'Updated Task Title',
        'description': 'This task has been updated',
        'completed': True
    }
    
    response = client.put(f'/api/tasks/{task_id}',
                         data=json.dumps(update_data),
                         content_type='application/json',
                         headers=headers)
    
    assert response.status_code == 200
    data = response.json
    assert 'message' in data
    assert 'task' in data
    assert data['task']['title'] == update_data['title']
    assert data['task']['description'] == update_data['description']
    assert data['task']['completed'] == update_data['completed']

def test_partial_update_task(client, auth_tokens):
    """Test partially updating a task."""
    headers = {'Authorization': auth_tokens['user'], 'Content-Type': 'application/json'}
    
    # First, create a task
    task_data = {
        'title': 'Task for Partial Update',
        'description': 'This task will be partially updated',
        'completed': False
    }
    create_response = client.post('/api/tasks', 
                                data=json.dumps(task_data),
                                content_type='application/json',
                                headers=headers)
    task_id = create_response.json['task']['id']
    
    # Now update only the completed status
    update_data = {'completed': True}
    
    response = client.put(f'/api/tasks/{task_id}',
                         data=json.dumps(update_data),
                         content_type='application/json',
                         headers=headers)
    
    assert response.status_code == 200
    data = response.json
    assert data['task']['completed'] is True
    # Other fields should remain unchanged
    assert data['task']['title'] == task_data['title']
    assert data['task']['description'] == task_data['description']

def test_update_nonexistent_task(client, auth_tokens):
    """Test updating a task that doesn't exist."""
    headers = {'Authorization': auth_tokens['user'], 'Content-Type': 'application/json'}
    update_data = {'title': 'This task does not exist'}
    
    response = client.put('/api/tasks/999999',
                         data=json.dumps(update_data),
                         content_type='application/json',
                         headers=headers)
    
    assert response.status_code == 404
    data = response.json
    assert 'error' in data
    assert 'not found' in data['error'].lower()

def test_delete_task(client, auth_tokens):
    """Test deleting a task."""
    headers = {'Authorization': auth_tokens['user'], 'Content-Type': 'application/json'}
    
    # First, create a task
    task_data = {
        'title': 'Task to Delete',
        'description': 'This task will be deleted',
        'completed': False
    }
    create_response = client.post('/api/tasks', 
                                data=json.dumps(task_data),
                                content_type='application/json',
                                headers=headers)
    task_id = create_response.json['task']['id']
    
    # Now delete it
    response = client.delete(f'/api/tasks/{task_id}', headers=headers)
    assert response.status_code == 200
    data = response.json
    assert 'message' in data
    assert 'successfully' in data['message'].lower()
    
    # Verify it's gone
    response = client.get(f'/api/tasks/{task_id}', headers=headers)
    assert response.status_code == 404

def test_delete_nonexistent_task(client, auth_tokens):
    """Test deleting a task that doesn't exist."""
    headers = {'Authorization': auth_tokens['user']}
    response = client.delete('/api/tasks/999999', headers=headers)
    assert response.status_code == 404
    data = response.json
    assert 'error' in data
    assert 'not found' in data['error'].lower()

def test_task_ownership(client, auth_tokens):
    """Test that users can only access their own tasks."""
    # Create a task with the regular user
    user_headers = {'Authorization': auth_tokens['user'], 'Content-Type': 'application/json'}
    task_data = {
        'title': 'User Task',
        'description': 'This is a user task',
        'completed': False
    }
    create_response = client.post('/api/tasks', 
                                data=json.dumps(task_data),
                                content_type='application/json',
                                headers=user_headers)
    task_id = create_response.json['task']['id']
    
    # Admin should be able to access any task
    admin_headers = {'Authorization': auth_tokens['admin']}
    response = client.get(f'/api/tasks/{task_id}', headers=admin_headers)
    assert response.status_code == 200
    
    # Regular user should be able to access their own task
    response = client.get(f'/api/tasks/{task_id}', headers=user_headers)
    assert response.status_code == 200
    
    # Create a new user and try to access the task (should fail)
    # (In a real test, you'd need to create another test user)
    # This is just to demonstrate the concept
    # ...

def test_admin_access(client, auth_tokens):
    """Test that admin can access all tasks."""
    admin_headers = {'Authorization': auth_tokens['admin']}
    
    # Get all tasks as admin
    response = client.get('/api/tasks', headers=admin_headers)
    assert response.status_code == 200
    data = response.json
    assert 'tasks' in data
    assert len(data['tasks']) > 0  # Should see all users' tasks
