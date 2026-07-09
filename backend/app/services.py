import uuid
from datetime import datetime, timedelta
from app.repositories import user_repo, ticket_repo, activity_log_repo, sla_repo, notification_repo, role_repo
from app.extensions import db

class TicketService:
    @staticmethod
    def calculate_priority(subject, description):
        critical_keywords = ['server down', 'payment failed', 'security', 'login failure', 'database error', 'crash', 'urgent']
        text = f"{subject} {description}".lower()
        
        for keyword in critical_keywords:
            if keyword in text:
                return 'Critical'
        return 'Medium' # Default

    @staticmethod
    def calculate_sla_deadline(priority):
        sla_configs = sla_repo.get_all()
        sla_map = {sla.priority: sla.resolution_hours for sla in sla_configs}
        
        hours = sla_map.get(priority, 24)
        return datetime.utcnow() + timedelta(hours=hours)

    @staticmethod
    def assign_ticket(ticket, department_id):
        agents = user_repo.get_agents_by_department(department_id)
        if not agents:
            return None
        
        # Find least busy agent
        least_busy_agent = None
        min_tickets = float('inf')
        
        for agent in agents:
            active_count = ticket_repo.get_active_tickets_count_by_agent(agent.id)
            if active_count < min_tickets:
                min_tickets = active_count
                least_busy_agent = agent
                
        return least_busy_agent.id if least_busy_agent else None

    @staticmethod
    def create_ticket(data, customer_id):
        priority = data.get('priority') or TicketService.calculate_priority(data['subject'], data['description'])
        sla_deadline = TicketService.calculate_sla_deadline(priority)
        
        ticket = ticket_repo.create(
            ticket_number=f"TKT-{uuid.uuid4().hex[:8].upper()}",
            subject=data['subject'],
            description=data['description'],
            category=data['category'],
            priority=priority,
            department_id=data.get('department_id'),
            customer_id=customer_id,
            sla_deadline=sla_deadline
        )
        
        # Auto assign if department is provided
        if ticket.department_id:
            assigned_agent_id = TicketService.assign_ticket(ticket, ticket.department_id)
            if assigned_agent_id:
                ticket_repo.update(ticket, assigned_to=assigned_agent_id)
                NotificationService.create(assigned_agent_id, ticket.id, 'Ticket Assigned', f"Ticket {ticket.ticket_number} assigned to you.")
        
        # Log Activity
        ActivityLogService.log(customer_id, ticket.id, 'Ticket Created', 'Customer created ticket')
        NotificationService.create(customer_id, ticket.id, 'Ticket Created', f"Your ticket {ticket.ticket_number} has been created.")
        
        return ticket

class ActivityLogService:
    @staticmethod
    def log(user_id, ticket_id, action, details, old_value=None, new_value=None):
        activity_log_repo.create(
            user_id=user_id,
            ticket_id=ticket_id,
            action=action,
            details=details,
            old_value=old_value,
            new_value=new_value
        )

class NotificationService:
    @staticmethod
    def create(user_id, ticket_id, notification_type, message):
        notification_repo.create(
            user_id=user_id,
            ticket_id=ticket_id,
            notification_type=notification_type,
            message=message
        )
