# Task Manager API

A RESTful API for managing tasks with user authentication, built with Flask, SQLAlchemy, and JWT authentication.

## Features

- **User Authentication**: Secure user registration and login with JWT tokens
- **Task Management**: Full CRUD operations for tasks
- **Role-Based Access Control**: Different permissions for admin and regular users
- **Pagination & Filtering**: Easily browse through tasks with pagination and filtering options
- **Comprehensive Documentation**: Interactive API documentation with Swagger UI
- **Unit Tests**: Extensive test coverage for all endpoints

## Tech Stack

- **Backend**: Python 3.8+
- **Framework**: Flask
- **Database**: SQLite (can be easily configured for PostgreSQL/MySQL)
- **Authentication**: JWT (JSON Web Tokens)
- **API Documentation**: OpenAPI 3.0 with Swagger UI
- **Testing**: pytest

## Getting Started

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/task-manager-api.git
   cd task-manager-api
   ```

2. **Create and activate a virtual environment**
   ```bash
   # On Windows
   python -m venv venv
   .\venv\Scripts\activate
   
   # On macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   - Copy `.env.example` to `.env`
   - Update the values in `.env` as needed
   ```bash
   cp .env.example .env
   ```

5. **Initialize the database**
   ```bash
   flask db upgrade
   ```

### Running the Application

```bash
# Start the development server
flask run

# The API will be available at http://localhost:5000
# API documentation will be available at http://localhost:5000/apidocs/
```

## API Documentation

Interactive API documentation is available at `/apidocs/` when the application is running. This provides:

- Detailed endpoint documentation
- Request/response schemas
- The ability to test endpoints directly from the browser

## Testing

Run the test suite with pytest:

```bash
# Run all tests
pytest

# Run tests with coverage report
pytest --cov=app --cov-report=term-missing
```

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

### Query Parameters for Task Filtering

- `page` - Page number (default: 1)
- `per_page` - Items per page (default: 10, max: 100)
- `completed` - Filter by completion status (true/false)
- `search` - Search in title and description

## Example Usage

### Register a new user

```http
POST /api/auth/register
Content-Type: application/json

{
  "username": "johndoe",
  "email": "john@example.com",
  "password": "securepassword123"
}
```

### Login

```http
POST /api/auth/login
Content-Type: application/json

{
  "username": "johndoe",
  "password": "securepassword123"
}
```

### Create a new task

```http
POST /api/tasks
Authorization: Bearer <your_jwt_token>
Content-Type: application/json

{
  "title": "Complete project documentation",
  "description": "Write comprehensive API documentation",
  "completed": false
}
```

## Project Structure

```
task-manager-api/
├── app.py                  # Application factory and main entry point
├── config.py               # Configuration settings
├── requirements.txt        # Project dependencies
├── .env.example            # Example environment variables
├── .gitignore
├── README.md               # This file
├── tests/                  # Test files
│   └── test_app.py         # Unit tests
├── migrations/             # Database migrations
├── models.py               # Database models
└── routes/                 # API routes
    ├── __init__.py
    ├── auth.py             # Authentication routes
    └── tasks.py            # Task management routes
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request
