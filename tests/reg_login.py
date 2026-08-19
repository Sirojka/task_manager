from typing import Any


def register_user(client, username: str, email: str, password: str = 'password123') -> Any:
    response = client.post('/auth/register', json={'username': username, 'email': email, 'password': password})

    return response


def login_user(client, username: str, password: str = 'password123') -> Any:
    response = client.post('/auth/login', data={'username': username, 'password': password})

    return response
