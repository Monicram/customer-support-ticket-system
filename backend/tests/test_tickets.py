def test_create_ticket(client, admin_token):
    response = client.post('/api/v1/tickets/', headers={
        "Authorization": f"Bearer {admin_token}"
    }, json={
        "subject": "Server is down",
        "description": "Urgent, server is crashing continuously.",
        "category": "Technical"
    })
    
    assert response.status_code == 201
    data = response.json
    assert "id" in data
    assert data["priority"] == "Critical" # Auto-priority detection should catch "server" and "urgent"

def test_get_tickets(client, admin_token):
    client.post('/api/v1/tickets/', headers={
        "Authorization": f"Bearer {admin_token}"
    }, json={
        "subject": "Test ticket",
        "description": "Test description",
        "category": "General"
    })
    
    response = client.get('/api/v1/tickets/', headers={
        "Authorization": f"Bearer {admin_token}"
    })
    
    assert response.status_code == 200
    data = response.json
    assert "tickets" in data
    assert len(data["tickets"]) >= 1

def test_delete_ticket(client, admin_token):
    # Create ticket
    create_resp = client.post('/api/v1/tickets/', headers={
        "Authorization": f"Bearer {admin_token}"
    }, json={
        "subject": "To be deleted",
        "description": "Delete me",
        "category": "General"
    })
    ticket_id = create_resp.json['id']
    
    # Delete ticket
    del_resp = client.delete(f'/api/v1/tickets/{ticket_id}', headers={
        "Authorization": f"Bearer {admin_token}"
    })
    assert del_resp.status_code == 200
    
    # Verify it doesn't show up in normal list
    list_resp = client.get('/api/v1/tickets/', headers={
        "Authorization": f"Bearer {admin_token}"
    })
    
    for t in list_resp.json['tickets']:
        assert t['id'] != ticket_id
