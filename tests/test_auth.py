def test_register_user(client):
    response = client.post('/auth/register', json={
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'password123'},
                           )

    assert response.status_code == 201

    data = response.json()

    assert data['id'] == 1
    assert data['username'] == 'testuser'
    assert data['email'] == 'test@example.com'
    assert 'hashed_password' not in data
    assert 'password' not in data

def test_register_duplicate_username(client):
    payload = {
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'password123',
    }

    response = client.post('/auth/register', json=payload)

    assert response.status_code == 201

    response = client.post('/auth/register', json={
        'username': 'testuser',
        'email': 'another@example.com',
        'password': 'password123'},
                           )

    assert response.status_code == 409
    assert response.json()['detail'] == 'Username or email already exists'

def test_register_duplicate_email(client):
    response = client.post('/auth/register', json={
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'password123'},
                           )

    assert response.status_code == 201

    response = client.post('/auth/register', json={
        'username': 'anotheruser',
        'email': 'test@example.com',
        'password': 'password123'},
                           )

    assert response.status_code == 409

def test_register_invalid_email(client):
    response = client.post('/auth/register', json={
        'username': 'testuser',
        'email': 'not-an-email',
        'password': 'password123'},
                           )

    assert response.status_code == 422

def test_login(client):
    client.post('/auth/register', json={
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'password123'},
                )

    response = client.post('/auth/login', data={
        'username': 'testuser',
        'password': 'password123'},
                           )

    assert response.status_code == 200

    data = response.json()

    assert 'access_token' in data
    assert data['token_type'] == 'bearer'
    assert data['access_token']

def test_login_invalid_password(client):
    client.post('/auth/register', json={
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'password123'},
                )

    response = client.post('/auth/login', data={
        'username': 'testuser',
        'password': 'wrong-password'},
                           )

    assert response.status_code == 401
    assert response.json()['detail'] == 'Incorrect username or password'

def test_login_nonexistent_user(client):
    response = client.post('/auth/login', data={
        'username': 'unknown',
        'password': 'password123'},
                           )

    assert response.status_code == 401
    assert response.json()['detail'] == 'Incorrect username or password'

def test_get_current_user(client):
    client.post('/auth/register', json={
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'password123'},
                )

    login_response = client.post('/auth/login', data={
        'username': 'testuser',
        'password': 'password123'},
                                 )

    token = login_response.json()['access_token']

    response = client.get('/auth/me', headers={
        'Authorization': f'Bearer {token}'},
                          )

    assert response.status_code == 200

    data = response.json()

    assert data['id'] == 1
    assert data['username'] == 'testuser'
    assert data['email'] == 'test@example.com'

def test_get_current_user_without_token(client):
    response = client.get('/auth/me')

    assert response.status_code == 401
