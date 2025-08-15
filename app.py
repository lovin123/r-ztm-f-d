"""
Task Manager API - Main Application

A production-ready RESTful API for task management with JWT authentication,
role-based access control, and comprehensive documentation.
"""

import os
from datetime import timedelta

from dotenv import load_dotenv
from flask import Flask, jsonify
from flask_bcrypt import Bcrypt
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from flasgger import Swagger

# Load environment variables
load_dotenv()

# Initialize extensions
db = SQLAlchemy()
jwt = JWTManager()
bcrypt = Bcrypt()
migrate = Migrate()


def create_app(test_config=None):
    """Application factory pattern with test configuration support.
    
    Args:
        test_config (dict, optional): Configuration for testing. Defaults to None.
    
    Returns:
        Flask: Configured Flask application instance
    """
    app = Flask(__name__)
    
    # Configuration
    app.config.update(
        # Security
        SECRET_KEY=os.getenv('SECRET_KEY', os.urandom(32).hex()),
        JWT_SECRET_KEY=os.getenv('JWT_SECRET_KEY', os.urandom(32).hex()),
        JWT_ACCESS_TOKEN_EXPIRES=timedelta(hours=1),
        JWT_REFRESH_TOKEN_EXPIRES=timedelta(days=30),
        
        # Database
        SQLALCHEMY_DATABASE_URI=os.getenv(
            'DATABASE_URL', 
            'sqlite:///task_manager.db'
        ),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        SQLALCHEMY_ENGINE_OPTIONS={
            'pool_pre_ping': True,
            'pool_recycle': 300,
        },
        
        # Swagger/OpenAPI
        SWAGGER={
            'title': 'Task Manager API',
            'version': '1.0.0',
            'uiversion': 3,
            'specs_route': '/apidocs/',
            'openapi': '3.0.0',
            'static_url_path': '/flasgger_static',
            'swagger_ui': True,
            'specs': [{
                'endpoint': 'api_spec',
                'route': '/api_spec.json',
                'rule_filter': lambda rule: True,
                'model_filter': lambda tag: True,
            }],
            'components': {
                'securitySchemes': {
                    'Bearer': {
                        'type': 'http',
                        'scheme': 'bearer',
                        'bearerFormat': 'JWT',
                    }
                }
            },
            'security': [{'Bearer': []}],
            'tags': [
                {'name': 'Authentication', 'description': 'User registration and authentication'},
                {'name': 'Tasks', 'description': 'Task management endpoints'}
            ]
        }
    )
    
    # Override with test config if provided
    if test_config:
        app.config.update(test_config)
    
    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)
    bcrypt.init_app(app)
    migrate.init_app(app, db)
    
    # Configure CORS
    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": os.getenv('ALLOWED_ORIGINS', '*').split(',')
            }
        },
        supports_credentials=True
    )
    
    # Initialize Swagger with external YAML file
    swagger = Swagger(
        app,
        template_file='docs/openapi.yaml',
        config=app.config['SWAGGER']
    )
    
    # Register blueprints
    register_blueprints(app)
    
    # Register error handlers
    register_error_handlers(app)
    
    # Register CLI commands
    register_commands(app)
    
    # Create tables (only in development)
    if app.config.get('ENV') == 'development':
        with app.app_context():
            db.create_all()
    
    return app


def register_blueprints(app):
    """Register Flask blueprints."""
    # Import here to avoid circular imports
    from routes.auth import auth_bp
    from routes.tasks import tasks_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(tasks_bp, url_prefix='/api')
    
    # Root endpoint
    @app.route('/')
    def index():
        """
        Welcome endpoint
        ---
        tags:
          - General
        responses:
          200:
            description: Welcome message with API information
            content:
              application/json:
                schema:
                  type: object
                  properties:
                    message:
                      type: string
                      example: "Welcome to Task Manager API"
                    version:
                      type: string
                      example: "1.0.0"
                    documentation:
                      type: string
                      example: "Visit /apidocs for API documentation"
        """
        return jsonify({
            'message': 'Welcome to Task Manager API',
            'version': '1.0.0',
            'documentation': 'Visit /apidocs for API documentation',
            'status': 'operational'
        })


def register_error_handlers(app):
    """Register error handlers."""
    @jwt.unauthorized_loader
    def unauthorized_callback(callback):
        return jsonify({
            'error': 'Missing or invalid token',
            'message': 'Authentication is required to access this resource.'
        }), 401
    
    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return jsonify({
            'error': 'Invalid token',
            'message': 'The provided token is invalid or expired.'
        }), 422
    
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({
            'error': 'Token has expired',
            'message': 'Please log in again to get a new token.'
        }), 401
    
    @jwt.revoked_token_loader
    def revoked_token_callback(jwt_header, jwt_payload):
        return jsonify({
            'error': 'Token has been revoked',
            'message': 'This token is no longer valid.'
        }), 401


def register_commands(app):
    """Register Click commands."""
    @app.cli.command('create-admin')
    def create_admin():
        """Create an admin user."""
        from models import User, UserRole
        from getpass import getpass
        
        username = input('Username: ')
        email = input('Email: ')
        password = getpass('Password: ')
        
        if User.query.filter_by(username=username).first():
            print('Error: Username already exists')
            return
            
        if User.query.filter_by(email=email).first():
            print('Error: Email already registered')
            return
        
        admin = User(
            username=username,
            email=email,
            role=UserRole.ADMIN
        )
        admin.set_password(password)
        
        db.session.add(admin)
        db.session.commit()
        print(f'Admin user {username} created successfully')


if __name__ == '__main__':
    app = create_app()
    app.run(
        host=os.getenv('HOST', '0.0.0.0'),
        port=int(os.getenv('PORT', 5000)),
        debug=os.getenv('FLASK_DEBUG', 'false').lower() == 'true'
    )
