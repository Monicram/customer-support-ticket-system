from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.repositories import user_repo, role_repo, department_repo
from app.utils import admin_required
from app.extensions import db
from sqlalchemy import func

user_bp = Blueprint('users', __name__)

@user_bp.route('/', methods=['GET'])
@jwt_required()
@admin_required()
def get_users():
    search = request.args.get('search')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    query = user_repo.model.query
    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            (user_repo.model.name.like(search_filter)) | 
            (user_repo.model.email.like(search_filter))
        )
        
    pagination = query.order_by(user_repo.model.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
    
    result = []
    for user in pagination.items:
        result.append({
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role.name,
            "department": user.department.name if user.department else None,
            "is_active": user.is_active,
            "last_login": user.last_login.isoformat() if user.last_login else None
        })
    return jsonify({
        "users": result,
        "total": pagination.total,
        "pages": pagination.pages,
        "current_page": page
    }), 200

@user_bp.route('/', methods=['POST'])
@jwt_required()
@admin_required()
def create_user():
    data = request.get_json()
    if not data.get('email') or not data.get('name') or not data.get('password') or not data.get('role_id'):
        return jsonify({"error": "Missing required fields"}), 400
        
    if user_repo.get_by_email(data['email']):
        return jsonify({"error": "Email already exists"}), 400
        
    user = user_repo.model(
        name=data['name'],
        email=data['email'],
        phone=data.get('phone'),
        role_id=data['role_id'],
        department_id=data.get('department_id')
    )
    user.set_password(data['password'])
    db.session.add(user)
    db.session.commit()
    
    return jsonify({"message": "User created successfully", "id": user.id}), 201

@user_bp.route('/<int:user_id>', methods=['PUT'])
@jwt_required()
@admin_required()
def update_user(user_id):
    data = request.get_json()
    user = user_repo.get_by_id(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
        
    updates = {}
    if 'name' in data: updates['name'] = data['name']
    if 'phone' in data: updates['phone'] = data['phone']
    if 'role_id' in data: updates['role_id'] = data['role_id']
    if 'department_id' in data: updates['department_id'] = data['department_id']
    if 'is_active' in data: updates['is_active'] = data['is_active']
    
    user_repo.update(user, **updates)
    return jsonify({"message": "User updated successfully"}), 200

@user_bp.route('/<int:user_id>', methods=['DELETE'])
@jwt_required()
@admin_required()
def delete_user(user_id):
    user = user_repo.get_by_id(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    
    # Cannot delete self
    if user.id == get_jwt_identity():
        return jsonify({"error": "Cannot delete your own account"}), 400
        
    user_repo.delete(user)
    return jsonify({"message": "User deleted successfully"}), 200

department_bp = Blueprint('departments', __name__)

@department_bp.route('/', methods=['GET'])
@jwt_required()
def get_departments():
    search = request.args.get('search')
    query = department_repo.model.query
    if search:
        query = query.filter(department_repo.model.name.like(f"%{search}%"))
        
    departments = query.all()
    
    result = []
    for d in departments:
        agent_count = user_repo.model.query.filter_by(department_id=d.id, role_id=2).count() # Assumes role 2 is Agent
        from app.models import Ticket
        ticket_count = Ticket.query.filter_by(department_id=d.id).count()
        result.append({
            "id": d.id, 
            "name": d.name,
            "agent_count": agent_count,
            "ticket_count": ticket_count
        })
    return jsonify(result), 200

@department_bp.route('/', methods=['POST'])
@jwt_required()
@admin_required()
def create_department():
    data = request.get_json()
    if not data.get('name'):
        return jsonify({"error": "Name is required"}), 400
        
    dept = department_repo.create(name=data['name'])
    return jsonify({"message": "Department created", "id": dept.id}), 201

@department_bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
@admin_required()
def update_department(id):
    data = request.get_json()
    dept = department_repo.get_by_id(id)
    if not dept:
        return jsonify({"error": "Not found"}), 404
        
    department_repo.update(dept, name=data.get('name', dept.name))
    return jsonify({"message": "Updated successfully"}), 200

@department_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
@admin_required()
def delete_department(id):
    dept = department_repo.get_by_id(id)
    if not dept:
        return jsonify({"error": "Not found"}), 404
        
    department_repo.delete(dept)
    return jsonify({"message": "Deleted successfully"}), 200
