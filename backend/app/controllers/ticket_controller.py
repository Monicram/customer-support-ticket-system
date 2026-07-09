from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.repositories import ticket_repo, user_repo, comment_repo, activity_log_repo
from app.services import TicketService, ActivityLogService, NotificationService
from app.utils import agent_or_admin_required, serialize_ticket
from app.extensions import db
from datetime import datetime

ticket_bp = Blueprint('tickets', __name__)

@ticket_bp.route('/', methods=['POST'])
@jwt_required()
def create_ticket():
    data = request.get_json()
    user_id = get_jwt_identity()
    
    required_fields = ['subject', 'description', 'category']
    for field in required_fields:
        if field not in data:
            return jsonify({"error": f"Missing {field}"}), 400
            
    ticket = TicketService.create_ticket(data, user_id)
    return jsonify(serialize_ticket(ticket)), 201

@ticket_bp.route('/', methods=['GET'])
@jwt_required()
def get_tickets():
    user_id = get_jwt_identity()
    user = user_repo.get_by_id(user_id)
    
    query = ticket_repo.model.query
    
    # Filter out soft-deleted tickets by default
    show_deleted = request.args.get('show_deleted', 'false').lower() == 'true'
    if not show_deleted:
        query = query.filter_by(is_deleted=False)
    
    # Filter based on role
    if user.role.name == 'Customer':
        query = query.filter_by(customer_id=user.id)
    elif user.role.name == 'Agent':
        query = query.filter_by(assigned_to=user.id)
        
    # Search & Filtering
    status = request.args.get('status')
    if status:
        query = query.filter_by(status=status)
        
    priority = request.args.get('priority')
    if priority:
        query = query.filter_by(priority=priority)
        
    search = request.args.get('search')
    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            (ticket_repo.model.ticket_number.like(search_filter)) | 
            (ticket_repo.model.subject.like(search_filter))
        )
        
    # Pagination
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    pagination = query.order_by(ticket_repo.model.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
    
    tickets = [serialize_ticket(t) for t in pagination.items]
    return jsonify({
        "tickets": tickets,
        "total": pagination.total,
        "pages": pagination.pages,
        "current_page": page
    }), 200

@ticket_bp.route('/<int:ticket_id>', methods=['GET'])
@jwt_required()
def get_ticket(ticket_id):
    user_id = get_jwt_identity()
    user = user_repo.get_by_id(user_id)
    ticket = ticket_repo.get_by_id(ticket_id)
    
    if not ticket:
        return jsonify({"error": "Ticket not found"}), 404
        
    # Check access
    if user.role.name == 'Customer' and ticket.customer_id != user.id:
        return jsonify({"error": "Access denied"}), 403
        
    data = serialize_ticket(ticket)
    # Include comments
    comments = []
    for c in ticket.comments:
        if c.is_internal and user.role.name == 'Customer':
            continue
        comments.append({
            "id": c.id,
            "user": c.user.name,
            "user_role": c.user.role.name,
            "content": c.content,
            "is_internal": c.is_internal,
            "created_at": c.created_at.isoformat()
        })
    data['comments'] = comments
    
    # Include activity logs if agent/admin
    if user.role.name in ['Admin', 'Agent']:
        logs = activity_log_repo.model.query.filter_by(ticket_id=ticket.id).order_by(activity_log_repo.model.created_at.desc()).all()
        data['logs'] = [{
            "id": l.id,
            "action": l.action,
            "details": l.details,
            "created_at": l.created_at.isoformat()
        } for l in logs]
        
    return jsonify(data), 200

@ticket_bp.route('/<int:ticket_id>/status', methods=['PATCH'])
@jwt_required()
@agent_or_admin_required()
def update_ticket_status(ticket_id):
    data = request.get_json()
    new_status = data.get('status')
    if not new_status:
         return jsonify({"error": "Status is required"}), 400
         
    ticket = ticket_repo.get_by_id(ticket_id)
    if not ticket:
        return jsonify({"error": "Ticket not found"}), 404
        
    old_status = ticket.status
    
    updates = {'status': new_status}
    if new_status in ['Resolved', 'Closed']:
        updates['resolved_at'] = datetime.utcnow()
        if new_status == 'Closed':
            updates['closed_at'] = datetime.utcnow()
        
        # Calculate resolution time
        if ticket.created_at:
            delta = datetime.utcnow() - ticket.created_at
            updates['resolution_time'] = int(delta.total_seconds() / 60) # in minutes
            
    ticket_repo.update(ticket, **updates)
    
    user_id = get_jwt_identity()
    ActivityLogService.log(user_id, ticket.id, 'Status Changed', f"Status changed from {old_status} to {new_status}")
    NotificationService.create(ticket.customer_id, ticket.id, 'Status Updated', f"Your ticket status changed to {new_status}")
    
    return jsonify(serialize_ticket(ticket)), 200

@ticket_bp.route('/<int:ticket_id>/comments', methods=['POST'])
@jwt_required()
def add_comment(ticket_id):
    data = request.get_json()
    content = data.get('content')
    is_internal = data.get('is_internal', False)
    
    if not content:
        return jsonify({"error": "Content is required"}), 400
        
    user_id = get_jwt_identity()
    user = user_repo.get_by_id(user_id)
    ticket = ticket_repo.get_by_id(ticket_id)
    
    if not ticket:
        return jsonify({"error": "Ticket not found"}), 404
        
    if user.role.name == 'Customer':
        is_internal = False # Customers can't post internal notes
        if ticket.customer_id != user.id:
            return jsonify({"error": "Access denied"}), 403
            
        # Update first response if it's the agent replying
    else:
        if not ticket.first_response_at and not is_internal:
            ticket_repo.update(ticket, first_response_at=datetime.utcnow())
            
    comment = comment_repo.create(
        ticket_id=ticket.id,
        user_id=user.id,
        content=content,
        is_internal=is_internal
    )
    
    # Notifications
    if user.role.name == 'Customer' and ticket.assigned_to:
        NotificationService.create(ticket.assigned_to, ticket.id, 'New Comment', "Customer replied to ticket")
    elif user.role.name in ['Agent', 'Admin'] and not is_internal:
        NotificationService.create(ticket.customer_id, ticket.id, 'New Comment', "Agent replied to your ticket")
        
    ActivityLogService.log(user.id, ticket.id, 'Comment Added', "Internal note added" if is_internal else "Reply added")
    
    return jsonify({"message": "Comment added successfully", "id": comment.id}), 201

@ticket_bp.route('/<int:ticket_id>/reassign', methods=['PATCH'])
@jwt_required()
@agent_or_admin_required()
def reassign_ticket(ticket_id):
    data = request.get_json()
    new_agent_id = data.get('agent_id')
    
    if not new_agent_id:
        return jsonify({"error": "Agent ID required"}), 400
        
    ticket = ticket_repo.get_by_id(ticket_id)
    if not ticket:
        return jsonify({"error": "Not found"}), 404
        
    old_agent = ticket.assigned_to
    ticket_repo.update(ticket, assigned_to=new_agent_id)
    
    user_id = get_jwt_identity()
    ActivityLogService.log(user_id, ticket.id, 'Ticket Reassigned', f"Reassigned from agent {old_agent} to {new_agent_id}")
    NotificationService.create(new_agent_id, ticket.id, 'Ticket Assigned', f"Ticket {ticket.ticket_number} assigned to you.")
    
    return jsonify({"message": "Reassigned successfully"}), 200

@ticket_bp.route('/<int:ticket_id>/priority', methods=['PATCH'])
@jwt_required()
@agent_or_admin_required()
def update_priority(ticket_id):
    data = request.get_json()
    priority = data.get('priority')
    
    ticket = ticket_repo.get_by_id(ticket_id)
    if not ticket:
        return jsonify({"error": "Not found"}), 404
        
    old_priority = ticket.priority
    ticket_repo.update(ticket, priority=priority)
    
    user_id = get_jwt_identity()
    ActivityLogService.log(user_id, ticket.id, 'Priority Changed', f"Priority changed from {old_priority} to {priority}")
    return jsonify({"message": "Priority updated"}), 200

@ticket_bp.route('/<int:ticket_id>', methods=['DELETE'])
@jwt_required()
@agent_or_admin_required()
def delete_ticket(ticket_id):
    ticket = ticket_repo.get_by_id(ticket_id)
    if not ticket:
        return jsonify({"error": "Not found"}), 404
        
    ticket_repo.update(ticket, is_deleted=True)
    ActivityLogService.log(get_jwt_identity(), ticket.id, 'Ticket Deleted', "Soft deleted ticket")
    return jsonify({"message": "Ticket deleted"}), 200

@ticket_bp.route('/<int:ticket_id>/restore', methods=['POST'])
@jwt_required()
@agent_or_admin_required()
def restore_ticket(ticket_id):
    ticket = ticket_repo.get_by_id(ticket_id)
    if not ticket:
        return jsonify({"error": "Not found"}), 404
        
    ticket_repo.update(ticket, is_deleted=False)
    ActivityLogService.log(get_jwt_identity(), ticket.id, 'Ticket Restored', "Restored ticket")
    return jsonify({"message": "Ticket restored"}), 200

@ticket_bp.route('/<int:ticket_id>/escalate', methods=['POST'])
@jwt_required()
@agent_or_admin_required()
def escalate_ticket(ticket_id):
    ticket = ticket_repo.get_by_id(ticket_id)
    if not ticket:
        return jsonify({"error": "Not found"}), 404
        
    ticket_repo.update(ticket, priority='Critical', status='Escalated')
    ActivityLogService.log(get_jwt_identity(), ticket.id, 'Ticket Escalated', "Escalated to Critical")
    NotificationService.create(ticket.customer_id, ticket.id, 'Status Updated', "Your ticket has been escalated.")
    return jsonify({"message": "Ticket escalated"}), 200

@ticket_bp.route('/bulk-assign', methods=['POST'])
@jwt_required()
@agent_or_admin_required()
def bulk_assign():
    data = request.get_json()
    ticket_ids = data.get('ticket_ids', [])
    agent_id = data.get('agent_id')
    
    if not ticket_ids or not agent_id:
        return jsonify({"error": "ticket_ids and agent_id required"}), 400
        
    for tid in ticket_ids:
        ticket = ticket_repo.get_by_id(tid)
        if ticket:
            ticket_repo.update(ticket, assigned_to=agent_id)
            ActivityLogService.log(get_jwt_identity(), ticket.id, 'Bulk Assign', f"Assigned to agent {agent_id}")
            
    return jsonify({"message": "Bulk assign completed"}), 200

@ticket_bp.route('/bulk-status', methods=['POST'])
@jwt_required()
@agent_or_admin_required()
def bulk_status():
    data = request.get_json()
    ticket_ids = data.get('ticket_ids', [])
    status = data.get('status')
    
    if not ticket_ids or not status:
        return jsonify({"error": "ticket_ids and status required"}), 400
        
    for tid in ticket_ids:
        ticket = ticket_repo.get_by_id(tid)
        if ticket:
            ticket_repo.update(ticket, status=status)
            ActivityLogService.log(get_jwt_identity(), ticket.id, 'Bulk Status', f"Status changed to {status}")
            
    return jsonify({"message": "Bulk status completed"}), 200
