"""
Tests for the authentication endpoints.
"""
import json
import pytest
from models import User, UserRole

def test_register_new_user(client, db):
    """Test registering a new user."""
    user_data = {
        'username': 'newuser',
        'email': 'newuser@example.com',
        'password': 'newpass123',
        'role': 'user'
    }
    
    response = client.post(
        '/api/auth/register',
        data=json.dumps(user_data),
        content_type='application/json'
    )
    
    assert response.status_code == 201
    data = response.json
    assert 'message' in data
    assert data['message'] == 'User registered successfully'
    assert 'user' in data
    assert data['user']['username'] == 'newuser'
    assert data['user']['email'] == 'newuser@example.com'
    assert data['user']['role'] == 'user'
    
    # Verify user was added to the database
    user = User.query.filter_by(username='newuser').first()
    assert user is not None
    assert user.email == 'newuser@example.com'
    assert user.role == UserRole.USER

def test_register_duplicate_username(client):
    """Test registering with a duplicate username."""
    user_data = {
        'username': 'testuser',  # Already exists in fixtures
        'email': 'another@example.com',
        'password': 'password123'
    }
    
    response = client.post(
        '/api/auth/register',
        data=json.dumps(user_data),
        content_type='application/json'
    )
    
    assert response.status_code == 400
    data = response.json
    assert 'error' in data
    assert 'Username already exists' in data['error']

def test_register_duplicate_email(client):
    """Test registering with a duplicate email."""
    user_data = {
        'username': 'anotheruser',
        'email': 'user@example.com',  # Already exists in fixtures
        'password': 'password123'
    }
    
    response = client.post(
        '/api/auth/register',
        data=json.dumps(user_data),
        content_type='application/json'
    )
    
    assert response.status_code == 400
    data = response.json
    assert 'error' in data
    assert 'Email already exists' in data['error']

def test_register_missing_fields(client):
    """Test registration with missing required fields."""
    # Missing password
    user_data = {
        'username': 'missingpass',
        'email': 'missing@example.com'
    }
    
    response = client.post(
        '/api/auth/register',
        data=json.dumps(user_data),
        content_type='application/json'
    )
    
    assert response.status_code == 400
    data = response.json
    assert 'error' in data
    assert 'password' in data['error']

def test_login_success(client):
    """Test successful user login."""
    login_data = {
        'username': 'testuser',
        'password': 'test123'
    }
    
    response = client.post(
        '/api/auth/login',
        data=json.dumps(login_data),
        content_type='application/json'
    )
    
    assert response.status_code == 200
    data = response.json
    assert 'access_token' in data
    assert 'user' in data
    assert data['user']['username'] == 'testuser'
    assert 'password' not in data['user']  # Password should never be in response

def test_login_invalid_credentials(client):
    """Test login with invalid credentials."""
    login_data = {
        'username': 'testuser',
        'password': 'wrongpassword'
    }
    
    response = client.post(
        '/api/auth/login',
        data=json.dumps(login_data),
        content_type='application/json'
    )
    
    assert response.status_code == 401
    data = response.json
    assert 'error' in data
    assert 'Invalid credentials' in data['error']

def test_get_profile_authenticated(client, auth_tokens):
    """Test getting user profile with valid token."""
    headers = {'Authorization': auth_tokens['user']}
    response = client.get('/api/auth/profile', headers=headers)
    
    assert response.status_code == 200
    data = response.json
    assert 'user' in data
    assert data['user']['username'] == 'testuser'
    assert 'password' not in data['user']  # Sensitive data should be excluded

def test_get_profile_unauthenticated(client):
    """Test getting profile without authentication."""
    response = client.get('/api/auth/profile')
    
    # Should return 422 for missing token
    assert response.status_code == 422
    data = response.json
    assert 'msg' in data
    assert 'Missing Authorization Header' in data['msg']

def test_get_profile_invalid_token(client):
    """Test getting profile with invalid token."""
    headers = {'Authorization': 'Bearer invalid.token.here'}
    response = client.get('/api/auth/profile', headers=headers)
    
    assert response.status_code == 422
    data = response.json
    assert 'msg' in data
    assert 'Not enough segments' in data['msg']

@pytest.mark.parametrize('user_role', ['user', 'admin'])
def test_user_roles(client, auth_tokens, user_role):
    """Test that user roles are correctly assigned and returned."""
    token = auth_tokens[user_role]
    headers = {'Authorization': token}
    
    # Get profile to verify role
    response = client.get('/api/auth/profile', headers=headers)
    assert response.status_code == 200
    data = response.json
    assert 'user' in data
    assert 'role' in data['user']
    assert data['user']['role'] == user_role
