from app.extensions import db
from app.models import User, Role, Department, Ticket, TicketComment, Attachment, SLAConfig, Notification, ActivityLog

class BaseRepository:
    def __init__(self, model):
        self.model = model

    def get_all(self):
        return self.model.query.all()

    def get_by_id(self, id):
        return self.model.query.get(id)

    def create(self, **kwargs):
        obj = self.model(**kwargs)
        db.session.add(obj)
        db.session.commit()
        return obj

    def update(self, obj, **kwargs):
        for key, value in kwargs.items():
            setattr(obj, key, value)
        db.session.commit()
        return obj

    def delete(self, obj):
        db.session.delete(obj)
        db.session.commit()

class UserRepository(BaseRepository):
    def __init__(self):
        super().__init__(User)
        
    def get_by_email(self, email):
        return self.model.query.filter_by(email=email).first()

    def get_agents_by_department(self, department_id):
        return self.model.query.join(Role).filter(Role.name == 'Agent', self.model.department_id == department_id).all()

class TicketRepository(BaseRepository):
    def __init__(self):
        super().__init__(Ticket)
        
    def get_active_tickets_count_by_agent(self, agent_id):
        return self.model.query.filter_by(assigned_to=agent_id).filter(self.model.status.in_(['Open', 'In Progress'])).count()

class RoleRepository(BaseRepository):
    def __init__(self):
        super().__init__(Role)
        
    def get_by_name(self, name):
        return self.model.query.filter_by(name=name).first()

# Instantiate repositories
user_repo = UserRepository()
ticket_repo = TicketRepository()
role_repo = RoleRepository()
department_repo = BaseRepository(Department)
comment_repo = BaseRepository(TicketComment)
attachment_repo = BaseRepository(Attachment)
sla_repo = BaseRepository(SLAConfig)
notification_repo = BaseRepository(Notification)
activity_log_repo = BaseRepository(ActivityLog)
