from tests.reg_login import register_user, login_user


def test_create_task(client):
    response = register_user(client, 'elon', 'elon@example.com')

    assert response.status_code == 201

    response = login_user(client, 'elon')

    assert response.status_code == 200

    token = response.json()['access_token']

    response = client.post('/tasks/', headers={'Authorization': f'Bearer {token}'},
                           json={'title': 'Test task', 'description': 'Task description'})

    assert response.status_code == 201

    data = response.json()

    assert data['id'] == 1
    assert data['title'] == 'Test task'
    assert data['description'] == 'Task description'
    assert data['status'] == 'todo'
    assert data['creator_id'] == 1
    assert data['assignee_id'] is None


def test_create_task_with_assignee(client):
    response = register_user(client, 'elon', 'elon@example.com')

    assert response.status_code == 201

    response = register_user(client, 'donald', 'donald@example.com')

    assert response.status_code == 201

    response = login_user(client, 'elon')

    assert response.status_code == 200

    token = response.json()['access_token']

    response = client.post('/tasks/', headers={'Authorization': f'Bearer {token}'},
                           json={'title': 'Assigned task', 'assignee_id': 2})

    assert response.status_code == 201
    assert response.json()['creator_id'] == 1
    assert response.json()['assignee_id'] == 2


def test_create_task_with_nonexistent_assignee(client):
    response = register_user(client, 'elon', 'elon@example.com')

    assert response.status_code == 201

    response = login_user(client, 'elon')

    assert response.status_code == 200

    token = response.json()['access_token']

    response = client.post('/tasks/', headers={'Authorization': f'Bearer {token}'},
                           json={'title': 'Assigned task', 'assignee_id': 999})

    assert response.status_code == 404
    assert response.json()['detail'] == 'Assignee not found'


def test_get_task(client):
    response = register_user(client, 'elon', 'elon@example.com')

    assert response.status_code == 201

    response = login_user(client, 'elon')

    assert response.status_code == 200

    token = response.json()['access_token']

    create_response = client.post('/tasks/', headers={'Authorization': f'Bearer {token}'},
                                  json={'title': 'Test task'})

    task_id = create_response.json()['id']

    response = client.get(f'/tasks/{task_id}', headers={'Authorization': f'Bearer {token}'})

    assert response.status_code == 200
    assert response.json()['id'] == task_id


def test_update_task(client):
    response = register_user(client, 'elon', 'elon@example.com')

    assert response.status_code == 201

    response = login_user(client, 'elon')

    assert response.status_code == 200

    token = response.json()['access_token']

    create_response = client.post('/tasks/', headers={'Authorization': f'Bearer {token}'},
                                  json={'title': 'Old title'})

    task_id = create_response.json()['id']

    response = client.patch(f'/tasks/{task_id}', headers={'Authorization': f'Bearer {token}'},
                            json={'title': 'New title'})

    assert response.status_code == 200
    assert response.json()['title'] == 'New title'


def test_assignee_cannot_update_task(client):
    response = register_user(client, 'elon', 'elon@example.com')

    assert response.status_code == 201

    response = login_user(client, 'elon')

    assert response.status_code == 200

    elon_token = response.json()['access_token']

    response = register_user(client, 'donald', 'donald@example.com')

    assert response.status_code == 201

    response = login_user(client, 'donald')

    assert response.status_code == 200

    donald_token = response.json()['access_token']

    create_response = client.post('/tasks/', headers={'Authorization': f'Bearer {elon_token}'},
                                  json={'title': 'Task', 'assignee_id': 2})

    task_id = create_response.json()['id']

    response = client.patch(f'/tasks/{task_id}', headers={'Authorization': f'Bearer {donald_token}'},
                            json={'title': 'Hacked title'})

    assert response.status_code == 403


def test_assignee_can_complete_task(client):
    response = register_user(client, 'elon', 'elon@example.com')

    assert response.status_code == 201

    response = login_user(client, 'elon')

    assert response.status_code == 200

    elon_token = response.json()['access_token']

    response = register_user(client, 'donald', 'donald@example.com')

    assert response.status_code == 201

    response = login_user(client, 'donald')

    assert response.status_code == 200

    donald_token = response.json()['access_token']

    create_response = client.post('/tasks/', headers={'Authorization': f'Bearer {elon_token}'},
                                  json={'title': 'Task', 'assignee_id': 2})

    task_id = create_response.json()['id']

    response = client.post(f'/tasks/{task_id}/complete', headers={'Authorization': f'Bearer {donald_token}'})

    assert response.status_code == 200
    assert response.json()['status'] == 'completed'


def test_get_task_includes_comments(client):
    response = register_user(client, 'elon', 'elon@example.com')

    assert response.status_code == 201

    response = login_user(client, 'elon')

    assert response.status_code == 200

    token = response.json()['access_token']

    task_response = client.post('/tasks/', headers={'Authorization': f'Bearer {token}'},
                                json={'title': 'Test task'})

    task_id = task_response.json()['id']

    client.post(f'/tasks/{task_id}/comments/', headers={'Authorization': f'Bearer {token}'},
                json={'text': 'First comment'})
    client.post(f'/tasks/{task_id}/comments/', headers={'Authorization': f'Bearer {token}'},
                json={'text': 'Second comment'})

    response = client.get(f'/tasks/{task_id}', headers={'Authorization': f'Bearer {token}'})

    assert response.status_code == 200

    data = response.json()

    assert len(data['comments']) == 2
    assert data['comments'][0]['text'] == 'First comment'
    assert data['comments'][1]['text'] == 'Second comment'
