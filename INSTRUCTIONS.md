# Task Manager API - Setup and Usage Instructions

This document provides detailed instructions for setting up, running, and using the Task Manager API.

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Setup](#setup)
3. [Configuration](#configuration)
4. [Running the Application](#running-the-application)
5. [API Documentation](#api-documentation)
6. [Testing](#testing)
7. [Deployment](#deployment)
8. [Troubleshooting](#troubleshooting)

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- SQLite (included with Python)
- Git (optional, for version control)

## Setup

1. **Clone the repository** (if you haven't already):
   ```bash
   git clone <repository-url>
   cd task-manager-api
   ```

2. **Create and activate a virtual environment**:
   ```bash
   # On Windows
   python -m venv venv
   .\venv\Scripts\activate
   
   # On macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Configuration

1. **Environment Variables**:
   Copy the example environment file and update the values:
   ```bash
   cp .env.example .env
   ```
   
   Edit the `.env` file with your configuration:
   ```
   SECRET_KEY=your-secret-key
   JWT_SECRET_KEY=your-jwt-secret
   DATABASE_URL=sqlite:///task_manager.db
   FLASK_ENV=development
   ```

2. **Database Setup**:
   Initialize the database and run migrations:
   ```bash
   flask db upgrade
   ```

## Running the Application

### Development Mode
```bash
flask run
```

The API will be available at `http://localhost:5000`

### Production Mode
For production, use a production WSGI server like Gunicorn:
```bash
pip install gunicorn
gunicorn -w 4 'app:create_app()'
```

## API Documentation

Interactive API documentation is available at `/apidocs/` when the application is running:
- Swagger UI: `http://localhost:5000/apidocs/`
- OpenAPI Spec: `http://localhost:5000/api_spec.json`

## Testing

### Running Tests
```bash
# Install test dependencies
pip install -r requirements-test.txt

# Run all tests
pytest

# Run with coverage report
pytest --cov=app --cov-report=term-missing

# Run specific test file
pytest tests/test_auth.py -v
```

### Test Users
Two test users are created automatically:
- **Admin User**:
  - Username: `admin`
  - Password: `admin123`
  - Role: Admin (can manage all tasks)

- **Regular User**:
  - Username: `testuser`
  - Password: `test123`
  - Role: User (can only manage own tasks)

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register a new user
- `POST /api/auth/login` - Login and get JWT token
- `GET /api/auth/profile` - Get current user profile

### Tasks
- `GET /api/tasks` - Get all tasks (with pagination and filtering)
- `GET /api/tasks/<task_id>` - Get a specific task
- `POST /api/tasks` - Create a new task
- `PUT /api/tasks/<task_id>` - Update a task
- `DELETE /api/tasks/<task_id>` - Delete a task

### Query Parameters
- `page` - Page number (default: 1)
- `per_page` - Items per page (default: 10, max: 100)
- `completed` - Filter by completion status (true/false)
- `search` - Search in title and description

## Deployment

### Heroku
1. Install the Heroku CLI
2. Create a new Heroku app:
   ```bash
   heroku create your-app-name
   ```
3. Set environment variables:
   ```bash
   heroku config:set SECRET_KEY=your-secret-key
   heroku config:set JWT_SECRET_KEY=your-jwt-secret
   heroku config:set FLASK_ENV=production
   ```
4. Deploy:
   ```bash
   git push heroku main
   heroku run flask db upgrade
   ```

### Docker
1. Build the Docker image:
   ```bash
   docker build -t task-manager-api .
   ```
2. Run the container:
   ```bash
   docker run -p 5000:5000 --env-file .env task-manager-api
   ```

## Troubleshooting

### Database Issues
- If you get database errors, try recreating the database:
  ```bash
  rm instance/task_manager.db
  flask db upgrade
  ```

### JWT Token Issues
- Ensure your system clock is synchronized
- Check that the JWT_SECRET_KEY matches between restarts

### Test Failures
- Make sure the test database is clean before running tests
- If tests fail with database errors, try deleting the test database:
  ```bash
  rm /tmp/test.db
  ```

## Support

For issues and feature requests, please use the issue tracker.
