from tests.reg_login import register_user, login_user


def test_register_user(client):
    response = register_user(client, 'testuser', 'test@example.com', 'password123')
    assert response.status_code == 201

    data = response.json()

    assert data['id'] == 1
    assert data['username'] == 'testuser'
    assert data['email'] == 'test@example.com'
    assert 'hashed_password' not in data
    assert 'password' not in data


def test_register_duplicate_username(client):
    response = register_user(client, 'testuser', 'test@example.com', 'password123')
    assert response.status_code == 201

    response = register_user(client, 'testuser', 'another@example.com', 'password123')
    assert response.status_code == 409
    assert response.json()['detail'] == 'Username or email already exists'


def test_register_duplicate_email(client):
    response = register_user(client, 'testuser', 'test@example.com', 'password123')
    assert response.status_code == 201

    response = register_user(client, 'anotheruser', 'test@example.com', 'password123')
    assert response.status_code == 409


def test_register_invalid_email(client):
    response = register_user(client, 'testuser', 'not-an-email', 'password123')
    assert response.status_code == 422


def test_login(client):
    response = register_user(client, 'testuser', 'test@example.com', 'password123')
    assert response.status_code == 201

    response = login_user(client, 'testuser', 'password123')
    assert response.status_code == 200

    data = response.json()

    assert 'access_token' in data
    assert data['token_type'] == 'bearer'
    assert data['access_token']


def test_login_invalid_password(client):
    response = register_user(client, 'testuser', 'test@example.com', 'password123')
    assert response.status_code == 201

    response = login_user(client, 'testuser', 'wrong-password')
    assert response.status_code == 401
    assert response.json()['detail'] == 'Incorrect username or password'


def test_login_nonexistent_user(client):
    response = login_user(client, 'unknown', 'password123')
    assert response.status_code == 401
    assert response.json()['detail'] == 'Incorrect username or password'


def test_get_current_user(client):
    response = register_user(client, 'testuser', 'test@example.com', 'password123')
    assert response.status_code == 201

    response = login_user(client, 'testuser', 'password123')
    assert response.status_code == 200

    token = response.json()['access_token']

    response = client.get('/auth/me', headers={'Authorization': f'Bearer {token}'})
    assert response.status_code == 200

    data = response.json()

    assert data['id'] == 1
    assert data['username'] == 'testuser'
    assert data['email'] == 'test@example.com'


def test_get_current_user_without_token(client):
    response = client.get('/auth/me')
    assert response.status_code == 401
