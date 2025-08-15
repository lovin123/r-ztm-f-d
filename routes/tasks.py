"""
Task routes for Task Manager API
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import Schema, fields, ValidationError
from sqlalchemy import or_
from app import db
from models import Task, User, UserRole

tasks_bp = Blueprint('tasks', __name__)

# Validation schemas
class TaskCreateSchema(Schema):
    title = fields.Str(required=True, validate=lambda x: len(x.strip()) > 0)
    description = fields.Str(missing='')
    completed = fields.Bool(missing=False)

class TaskUpdateSchema(Schema):
    title = fields.Str(validate=lambda x: len(x.strip()) > 0)
    description = fields.Str()
    completed = fields.Bool()

def get_current_user():
    """Helper function to get current user"""
    current_user_id = get_jwt_identity()
    return User.query.get(current_user_id)

@tasks_bp.route('/tasks', methods=['GET'])
@jwt_required()
def get_tasks():
    """Get all tasks with pagination and filtering"""
    current_user = get_current_user()
    if not current_user:
        return jsonify({'error': 'User not found'}), 404
    
    # Pagination parameters
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 10, type=int), 100)
    
    # Build query
    query = Task.query
    
    # Role-based access: regular users see only their tasks, admins see all
    if current_user.role != UserRole.ADMIN:
        query = query.filter_by(user_id=current_user.id)
    
    # Filtering
    completed = request.args.get('completed')
    if completed is not None:
        completed_bool = completed.lower() in ['true', '1', 'yes']
        query = query.filter_by(completed=completed_bool)
    
    # Search functionality
    search = request.args.get('search')
    if search:
        search_term = f"%{search}%"
        query = query.filter(or_(
            Task.title.ilike(search_term),
            Task.description.ilike(search_term)
        ))
    
    # Order by creation date (newest first)
    query = query.order_by(Task.created_at.desc())
    
    # Paginate
    pagination = query.paginate(
        page=page, 
        per_page=per_page, 
        error_out=False
    )
    
    tasks = [task.to_dict() for task in pagination.items]
    
    return jsonify({
        'tasks': tasks,
        'pagination': {
            'page': pagination.page,
            'per_page': pagination.per_page,
            'total': pagination.total,
            'pages': pagination.pages,
            'has_next': pagination.has_next,
            'has_prev': pagination.has_prev
        }
    }), 200

@tasks_bp.route('/tasks/<int:task_id>', methods=['GET'])
@jwt_required()
def get_task(task_id):
    """Get a specific task by ID"""
    current_user = get_current_user()
    if not current_user:
        return jsonify({'error': 'User not found'}), 404
    
    task = Task.query.get(task_id)
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    # Check permissions: users can only access their own tasks, admins can access all
    if current_user.role != UserRole.ADMIN and task.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    return jsonify({'task': task.to_dict()}), 200

@tasks_bp.route('/tasks', methods=['POST'])
@jwt_required()
def create_task():
    """Create a new task"""
    current_user = get_current_user()
    if not current_user:
        return jsonify({'error': 'User not found'}), 404
    
    schema = TaskCreateSchema()
    
    try:
        data = schema.load(request.json)
    except ValidationError as err:
        return jsonify({'error': 'Validation failed', 'details': err.messages}), 400
    
    task = Task(
        title=data['title'].strip(),
        description=data['description'],
        completed=data['completed'],
        user_id=current_user.id
    )
    
    db.session.add(task)
    db.session.commit()
    
    return jsonify({
        'message': 'Task created successfully',
        'task': task.to_dict()
    }), 201

@tasks_bp.route('/tasks/<int:task_id>', methods=['PUT'])
@jwt_required()
def update_task(task_id):
    """Update a specific task"""
    current_user = get_current_user()
    if not current_user:
        return jsonify({'error': 'User not found'}), 404
    
    task = Task.query.get(task_id)
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    # Check permissions: users can only update their own tasks, admins can update all
    if current_user.role != UserRole.ADMIN and task.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    schema = TaskUpdateSchema()
    
    try:
        data = schema.load(request.json)
    except ValidationError as err:
        return jsonify({'error': 'Validation failed', 'details': err.messages}), 400
    
    # Update task fields
    if 'title' in data:
        task.title = data['title'].strip()
    if 'description' in data:
        task.description = data['description']
    if 'completed' in data:
        task.completed = data['completed']
    
    db.session.commit()
    
    return jsonify({
        'message': 'Task updated successfully',
        'task': task.to_dict()
    }), 200

@tasks_bp.route('/tasks/<int:task_id>', methods=['DELETE'])
@jwt_required()
def delete_task(task_id):
    """Delete a specific task"""
    current_user = get_current_user()
    if not current_user:
        return jsonify({'error': 'User not found'}), 404
    
    task = Task.query.get(task_id)
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    # Check permissions: users can only delete their own tasks, admins can delete all
    if current_user.role != UserRole.ADMIN and task.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    db.session.delete(task)
    db.session.commit()
    
    return jsonify({'message': 'Task deleted successfully'}), 200
