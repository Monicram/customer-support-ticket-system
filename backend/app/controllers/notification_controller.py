from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.repositories import notification_repo
from app.extensions import db

notification_bp = Blueprint('notifications', __name__)

@notification_bp.route('/', methods=['GET'])
@jwt_required()
def get_notifications():
    user_id = get_jwt_identity()
    unread_only = request.args.get('unread_only', 'false').lower() == 'true'
    
    query = notification_repo.model.query.filter_by(user_id=user_id)
    if unread_only:
        query = query.filter_by(is_read=False)
        
    notifications = query.order_by(notification_repo.model.created_at.desc()).all()
    
    result = [{
        "id": n.id,
        "type": n.notification_type,
        "message": n.message,
        "is_read": n.is_read,
        "ticket_id": n.ticket_id,
        "created_at": n.created_at.isoformat()
    } for n in notifications]
    
    return jsonify(result), 200

@notification_bp.route('/<int:notification_id>/read', methods=['PATCH'])
@jwt_required()
def mark_read(notification_id):
    user_id = get_jwt_identity()
    notification = notification_repo.get_by_id(notification_id)
    
    if not notification or notification.user_id != user_id:
        return jsonify({"error": "Not found or access denied"}), 404
        
    notification_repo.update(notification, is_read=True)
    return jsonify({"message": "Marked as read"}), 200

@notification_bp.route('/read-all', methods=['POST'])
@jwt_required()
def mark_all_read():
    user_id = get_jwt_identity()
    notification_repo.model.query.filter_by(user_id=user_id, is_read=False).update({'is_read': True})
    db.session.commit()
    return jsonify({"message": "All marked as read"}), 200

@notification_bp.route('/<int:notification_id>', methods=['DELETE'])
@jwt_required()
def delete_notification(notification_id):
    user_id = get_jwt_identity()
    notification = notification_repo.get_by_id(notification_id)
    
    if not notification or notification.user_id != user_id:
        return jsonify({"error": "Not found or access denied"}), 404
        
    notification_repo.delete(notification)
    return jsonify({"message": "Notification deleted"}), 200
