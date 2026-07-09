from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity, get_jwt
from app.repositories import user_repo, role_repo
from app.services import ActivityLogService
from app.extensions import db
from app.models import TokenBlocklist, User
import re

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({"error": "Missing email or password"}), 400

    user = user_repo.get_by_email(email)
    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid email or password"}), 401

    if not user.is_active:
        return jsonify({"error": "Account is inactive"}), 403

    access_token = create_access_token(identity=user.id)
    refresh_token = create_refresh_token(identity=user.id)

    # Log activity
    ActivityLogService.log(user.id, None, 'Login', 'User logged in successfully')

    # Update last login
    from datetime import datetime
    user_repo.update(user, last_login=datetime.utcnow())

    return jsonify({
        "access_token": access_token,
        "refresh_token": refresh_token,
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role.name,
            "department": user.department.name if user.department else None
        }
    }), 200

@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    current_user_id = get_jwt_identity()
    new_access_token = create_access_token(identity=current_user_id)
    return jsonify(access_token=new_access_token), 200

@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_me():
    user_id = get_jwt_identity()
    user = user_repo.get_by_id(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
        
    return jsonify({
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "phone": user.phone,
        "role": user.role.name,
        "department": user.department.name if user.department else None,
        "avatar": user.avatar
    }), 200

def is_strong_password(password):
    if len(password) < 8:
        return False
    if not re.search(r"[a-z]", password):
        return False
    if not re.search(r"[A-Z]", password):
        return False
    if not re.search(r"[0-9]", password):
        return False
    return True

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    name = data.get('name')

    if not email or not password or not name:
        return jsonify({"error": "Missing required fields"}), 400

    if user_repo.get_by_email(email):
        return jsonify({"error": "Email is already registered"}), 400

    if not is_strong_password(password):
        return jsonify({"error": "Password must be at least 8 characters, include an uppercase letter, a lowercase letter, and a number"}), 400

    # Default to customer role
    customer_role = role_repo.get_by_name('Customer')
    
    user = User(
        name=name,
        email=email,
        role_id=customer_role.id
    )
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    ActivityLogService.log(user.id, None, 'Registered', 'User created an account')

    return jsonify({"message": "Registration successful"}), 201

@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    jti = get_jwt()["jti"]
    db.session.add(TokenBlocklist(jti=jti))
    db.session.commit()
    return jsonify(msg="Successfully logged out"), 200

@auth_bp.route('/change-password', methods=['PATCH'])
@jwt_required()
def change_password():
    data = request.get_json()
    current_password = data.get('current_password')
    new_password = data.get('new_password')

    user = user_repo.get_by_id(get_jwt_identity())
    
    if not user.check_password(current_password):
        return jsonify({"error": "Incorrect current password"}), 400

    if not is_strong_password(new_password):
        return jsonify({"error": "New password does not meet strength requirements"}), 400

    user.set_password(new_password)
    db.session.commit()
    
    ActivityLogService.log(user.id, None, 'Password Changed', 'User changed password')
    return jsonify({"message": "Password updated successfully"}), 200

@auth_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    data = request.get_json()
    user = user_repo.get_by_id(get_jwt_identity())
    
    updates = {}
    if 'name' in data: updates['name'] = data['name']
    if 'phone' in data: updates['phone'] = data['phone']
    
    user_repo.update(user, **updates)
    return jsonify({"message": "Profile updated successfully"}), 200
