from tests.reg_login import register_user, login_user


def test_create_comment(client):
    response = register_user(client, 'elon', 'elon@example.com')

    assert response.status_code == 201

    response = login_user(client, 'elon')

    assert response.status_code == 200

    token = response.json()['access_token']

    task_response = client.post('/tasks/', headers={'Authorization': f'Bearer {token}'},
                                json={'title': 'Test task'})

    task_id = task_response.json()['id']

    response = client.post(f'/tasks/{task_id}/comments/', headers={'Authorization': f'Bearer {token}'},
                           json={'text': 'Test comment'})

    assert response.status_code == 201

    data = response.json()

    assert data['id'] == 1
    assert data['text'] == 'Test comment'
    assert data['author_id'] == 1
    assert data['task_id'] == task_id


def test_create_comment_for_nonexistent_task(client):
    response = register_user(client, 'elon', 'elon@example.com')

    assert response.status_code == 201

    response = login_user(client, 'elon')

    assert response.status_code == 200

    token = response.json()['access_token']

    response = client.post('/tasks/999/comments/', headers={'Authorization': f'Bearer {token}'},
                           json={'text': 'Test comment'})

    assert response.status_code == 404
    assert response.json()['detail'] == 'Task not found'


def test_get_comments(client):
    response = register_user(client, 'elon', 'elon@example.com')

    assert response.status_code == 201

    response = login_user(client, 'elon')

    assert response.status_code == 200

    token = response.json()['access_token']

    task_response = client.post('/tasks/', headers={'Authorization': f'Bearer {token}'},
                                json={'title': 'Test task'})

    task_id = task_response.json()['id']

    for text in ('First comment', 'Second comment'):
        response = client.post(f'/tasks/{task_id}/comments/', headers={'Authorization': f'Bearer {token}'},
                               json={'text': text})

        assert response.status_code == 201

    response = client.get(f'/tasks/{task_id}/comments/', headers={'Authorization': f'Bearer {token}'})

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 2
    assert data[0]['text'] == 'First comment'
    assert data[1]['text'] == 'Second comment'


def test_delete_comment(client):
    response = register_user(client, 'elon', 'elon@example.com')

    assert response.status_code == 201

    response = login_user(client, 'elon')

    assert response.status_code == 200

    token = response.json()['access_token']

    task_response = client.post('/tasks/', headers={'Authorization': f'Bearer {token}'},
                                json={'title': 'Test task'})

    task_id = task_response.json()['id']

    comment_response = client.post(f'/tasks/{task_id}/comments/', headers={'Authorization': f'Bearer {token}'},
                                   json={'text': 'Test comment'})

    comment_id = comment_response.json()['id']

    response = client.delete(f'/tasks/{task_id}/comments/{comment_id}',
                             headers={'Authorization': f'Bearer {token}'})

    assert response.status_code == 204

    response = client.get(f'/tasks/{task_id}/comments/', headers={'Authorization': f'Bearer {token}'})

    assert response.status_code == 200
    assert response.json() == []


def test_another_user_cannot_delete_comment(client):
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

    task_response = client.post('/tasks/', headers={'Authorization': f'Bearer {elon_token}'},
                                json={'title': 'Test task'})

    task_id = task_response.json()['id']

    comment_response = client.post(f'/tasks/{task_id}/comments/',
                                   headers={'Authorization': f'Bearer {donald_token}'},
                                   json={'text': 'Bob comment'})

    comment_id = comment_response.json()['id']

    response = client.delete(f'/tasks/{task_id}/comments/{comment_id}',
                             headers={'Authorization': f'Bearer {elon_token}'})

    assert response.status_code == 403


def test_delete_task_deletes_comments(client):
    response = register_user(client, 'elon', 'elon@example.com')

    assert response.status_code == 201

    response = login_user(client, 'elon')

    assert response.status_code == 200

    token = response.json()['access_token']

    task_response = client.post('/tasks/', headers={'Authorization': f'Bearer {token}'},
                                json={'title': 'Test task'})

    task_id = task_response.json()['id']

    comment_response = client.post(f'/tasks/{task_id}/comments/', headers={'Authorization': f'Bearer {token}'},
                                   json={'text': 'Test comment'})

    assert comment_response.status_code == 201

    response = client.delete(f'/tasks/{task_id}', headers={'Authorization': f'Bearer {token}'})

    assert response.status_code == 204

    response = client.get(f'/tasks/{task_id}/comments/', headers={'Authorization': f'Bearer {token}'})

    assert response.status_code == 404
