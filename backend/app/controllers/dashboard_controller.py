from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.repositories import ticket_repo, user_repo
from app.utils import admin_required
from app.extensions import db
from sqlalchemy import func
import datetime

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/stats', methods=['GET'])
@jwt_required()
@admin_required()
def get_stats():
    # Basic counts
    total_tickets = ticket_repo.model.query.count()
    open_tickets = ticket_repo.model.query.filter_by(status='Open').count()
    in_progress = ticket_repo.model.query.filter_by(status='In Progress').count()
    resolved = ticket_repo.model.query.filter_by(status='Resolved').count()
    closed = ticket_repo.model.query.filter_by(status='Closed').count()
    critical = ticket_repo.model.query.filter_by(priority='Critical').count()
    
    today = datetime.datetime.utcnow().date()
    todays_tickets = ticket_repo.model.query.filter(func.date(ticket_repo.model.created_at) == today).count()
    
    # Overdue SLA
    overdue_sla = ticket_repo.model.query.filter(
        ticket_repo.model.status.notin_(['Resolved', 'Closed']),
        ticket_repo.model.sla_deadline < datetime.datetime.utcnow()
    ).count()

    # Average Resolution Time (in minutes)
    avg_res_time_query = db.session.query(func.avg(ticket_repo.model.resolution_time)).filter(ticket_repo.model.resolution_time.isnot(None)).scalar()
    avg_resolution_time = round(float(avg_res_time_query or 0), 2)

    return jsonify({
        "total_tickets": total_tickets,
        "open_tickets": open_tickets,
        "in_progress": in_progress,
        "resolved": resolved,
        "closed": closed,
        "critical": critical,
        "overdue_sla": overdue_sla,
        "todays_tickets": todays_tickets,
        "avg_resolution_time": avg_resolution_time
    }), 200

@dashboard_bp.route('/charts/status', methods=['GET'])
@jwt_required()
@admin_required()
def get_tickets_by_status():
    stats = db.session.query(ticket_repo.model.status, func.count(ticket_repo.model.id)).group_by(ticket_repo.model.status).all()
    return jsonify([{"status": s[0], "count": s[1]} for s in stats]), 200

@dashboard_bp.route('/charts/priority', methods=['GET'])
@jwt_required()
@admin_required()
def get_tickets_by_priority():
    stats = db.session.query(ticket_repo.model.priority, func.count(ticket_repo.model.id)).group_by(ticket_repo.model.priority).all()
    return jsonify([{"priority": s[0], "count": s[1]} for s in stats]), 200

@dashboard_bp.route('/charts/trends', methods=['GET'])
@jwt_required()
@admin_required()
def get_trends():
    # Monthly trends (tickets created per month)
    stats = db.session.query(
        func.date_format(ticket_repo.model.created_at, '%Y-%m').label('month'), 
        func.count(ticket_repo.model.id)
    ).group_by('month').order_by('month').limit(12).all()
    
    return jsonify([{"period": s[0], "count": s[1]} for s in stats]), 200

@dashboard_bp.route('/charts/agent-performance', methods=['GET'])
@jwt_required()
@admin_required()
def get_agent_performance():
    from app.models import User
    stats = db.session.query(
        User.name, 
        func.count(ticket_repo.model.id).label('resolved_count')
    ).join(ticket_repo.model, User.id == ticket_repo.model.assigned_to)\
     .filter(ticket_repo.model.status == 'Resolved')\
     .group_by(User.id).order_by(func.count(ticket_repo.model.id).desc()).limit(10).all()
     
    return jsonify([{"agent": s[0], "resolved": s[1]} for s in stats]), 200

@dashboard_bp.route('/charts/department-performance', methods=['GET'])
@jwt_required()
@admin_required()
def get_department_performance():
    from app.models import Department
    stats = db.session.query(
        Department.name, 
        func.count(ticket_repo.model.id).label('ticket_count')
    ).outerjoin(ticket_repo.model, Department.id == ticket_repo.model.department_id)\
     .group_by(Department.id).all()
     
    return jsonify([{"department": s[0], "count": s[1]} for s in stats]), 200
