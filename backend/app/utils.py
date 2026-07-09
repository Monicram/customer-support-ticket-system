from functools import wraps
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
from flask import jsonify
from app.repositories import user_repo, role_repo

def admin_required():
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            verify_jwt_in_request()
            user_id = get_jwt_identity()
            user = user_repo.get_by_id(user_id)
            if not user or user.role.name != 'Admin':
                return jsonify({"error": "Admins only!"}), 403
            return fn(*args, **kwargs)
        return decorator
    return wrapper

def agent_or_admin_required():
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            verify_jwt_in_request()
            user_id = get_jwt_identity()
            user = user_repo.get_by_id(user_id)
            if not user or user.role.name not in ['Admin', 'Agent']:
                return jsonify({"error": "Agents or Admins only!"}), 403
            return fn(*args, **kwargs)
        return decorator
    return wrapper

def serialize_ticket(ticket):
    return {
        "id": ticket.id,
        "ticket_number": ticket.ticket_number,
        "subject": ticket.subject,
        "description": ticket.description,
        "category": ticket.category,
        "priority": ticket.priority,
        "status": ticket.status,
        "customer": ticket.customer.name if ticket.customer else None,
        "assigned_to": ticket.agent.name if ticket.agent else "Unassigned",
        "department": ticket.department.name if ticket.department else None,
        "created_at": ticket.created_at.isoformat() if ticket.created_at else None,
        "updated_at": ticket.updated_at.isoformat() if ticket.updated_at else None,
        "sla_deadline": ticket.sla_deadline.isoformat() if ticket.sla_deadline else None,
        "is_overdue": ticket.sla_deadline and ticket.sla_deadline < ticket.updated_at if ticket.status not in ['Resolved', 'Closed'] else False
    }

def allowed_file(filename, allowed_extensions):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in allowed_extensions
