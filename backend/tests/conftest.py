import pytest
from app import create_app
from app.extensions import db
from app.models import User, Role, Department
from werkzeug.security import generate_password_hash

@pytest.fixture
def app():
    app = create_app()
    app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "JWT_SECRET_KEY": "test-jwt-secret"
    })

    with app.app_context():
        db.create_all()
        
        # Seed basic roles
        admin_role = Role(name='Admin')
        agent_role = Role(name='Agent')
        cust_role = Role(name='Customer')
        db.session.add_all([admin_role, agent_role, cust_role])
        
        # Seed test department
        dept = Department(name='IT Support')
        db.session.add(dept)
        db.session.commit()
        
        # Seed test admin
        admin = User(name='Admin Test', email='admin@test.com', role_id=admin_role.id)
        admin.set_password('pass123')
        db.session.add(admin)
        db.session.commit()

        yield app

        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def admin_token(client):
    response = client.post('/api/v1/auth/login', json={
        "email": "admin@test.com",
        "password": "pass123"
    })
    return response.json['access_token']
