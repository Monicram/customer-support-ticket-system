def test_login_success(client):
    response = client.post('/api/v1/auth/login', json={
        "email": "admin@test.com",
        "password": "pass123"
    })
    assert response.status_code == 200
    assert "access_token" in response.json

def test_login_failure(client):
    response = client.post('/api/v1/auth/login', json={
        "email": "admin@test.com",
        "password": "wrong"
    })
    assert response.status_code == 401

def test_register_success(client):
    response = client.post('/api/v1/auth/register', json={
        "name": "New User",
        "email": "new@test.com",
        "password": "StrongPassword1!"
    })
    assert response.status_code == 201

def test_register_weak_password(client):
    response = client.post('/api/v1/auth/register', json={
        "name": "New User",
        "email": "new2@test.com",
        "password": "weak"
    })
    assert response.status_code == 400

def test_logout(client, admin_token):
    response = client.post('/api/v1/auth/logout', headers={
        "Authorization": f"Bearer {admin_token}"
    })
    assert response.status_code == 200
    
    # Verify token is blocklisted
    response2 = client.get('/api/v1/auth/me', headers={
        "Authorization": f"Bearer {admin_token}"
    })
    assert response2.status_code == 401
