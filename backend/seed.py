import random
import uuid
from faker import Faker
from app import create_app
from app.extensions import db
from app.models import Role, Department, User, SLAConfig, Ticket, TicketComment, Notification, ActivityLog

fake = Faker()

def seed_data():
    app = create_app()
    with app.app_context():
        # Check if already seeded
        if Role.query.first():
            print("Database already seeded. Skipping.")
            return

        print("Seeding database...")
        
        # 1. Seed Roles
        roles = {
            'Admin': Role(name='Admin'),
            'Agent': Role(name='Agent'),
            'Customer': Role(name='Customer')
        }
        for role in roles.values():
            db.session.add(role)
        db.session.commit()

        # 2. Seed Departments
        departments = {
            'IT': Department(name='IT Support'),
            'Billing': Department(name='Billing'),
            'HR': Department(name='Human Resources'),
            'Sales': Department(name='Sales')
        }
        for dept in departments.values():
            db.session.add(dept)
        db.session.commit()

        # 3. Seed SLA Configs
        slas = [
            SLAConfig(priority='Low', resolution_hours=48),
            SLAConfig(priority='Medium', resolution_hours=24),
            SLAConfig(priority='High', resolution_hours=8),
            SLAConfig(priority='Critical', resolution_hours=2)
        ]
        db.session.add_all(slas)
        db.session.commit()

        # 4. Seed Users
        # Admin
        admin = User(
            name='Super Admin',
            email='admin@example.com',
            phone=fake.phone_number(),
            role_id=roles['Admin'].id,
            department_id=departments['IT'].id
        )
        admin.set_password('password123')
        db.session.add(admin)

        # Agents
        agents = []
        dept_list = list(departments.values())
        for i in range(5):
            agent = User(
                name=fake.name(),
                email=f'agent{i+1}@example.com',
                phone=fake.phone_number(),
                role_id=roles['Agent'].id,
                department_id=random.choice(dept_list).id
            )
            agent.set_password('password123')
            agents.append(agent)
            db.session.add(agent)

        # Customers
        customers = []
        for i in range(20):
            customer = User(
                name=fake.name(),
                email=f'customer{i+1}@example.com',
                phone=fake.phone_number(),
                role_id=roles['Customer'].id
            )
            customer.set_password('password123')
            customers.append(customer)
            db.session.add(customer)
        
        db.session.commit()

        # 5. Seed Tickets
        categories = ['Hardware', 'Software', 'Network', 'Account', 'Other']
        priorities = ['Low', 'Medium', 'High', 'Critical']
        statuses = ['Open', 'In Progress', 'Waiting for Customer', 'Resolved', 'Closed']
        
        tickets = []
        for i in range(50):
            customer = random.choice(customers)
            dept = random.choice(dept_list)
            agent = random.choice([a for a in agents if a.department_id == dept.id] + [None])
            
            ticket = Ticket(
                ticket_number=f"TKT-{fake.random_int(min=10000, max=99999)}",
                subject=fake.sentence(nb_words=6),
                description=fake.paragraph(nb_sentences=3),
                category=random.choice(categories),
                priority=random.choice(priorities),
                status=random.choice(statuses),
                customer_id=customer.id,
                assigned_to=agent.id if agent else None,
                department_id=dept.id
            )
            db.session.add(ticket)
            tickets.append(ticket)
        
        db.session.commit()

        # 6. Seed Comments and Activity Logs
        for ticket in tickets:
            # Add a comment
            comment = TicketComment(
                ticket_id=ticket.id,
                user_id=ticket.customer_id,
                content=fake.paragraph(nb_sentences=2)
            )
            db.session.add(comment)
            
            if ticket.assigned_to:
                agent_comment = TicketComment(
                    ticket_id=ticket.id,
                    user_id=ticket.assigned_to,
                    content=fake.paragraph(nb_sentences=2),
                    is_internal=random.choice([True, False])
                )
                db.session.add(agent_comment)

            # Add activity log
            log = ActivityLog(
                user_id=ticket.customer_id,
                ticket_id=ticket.id,
                action='Ticket Created',
                details='Customer created a new ticket'
            )
            db.session.add(log)
            
        db.session.commit()
        print("Database seeding completed successfully.")

if __name__ == '__main__':
    seed_data()
