from http import HTTPStatus

from fastapi_zero.schemas import UserPublic


def test_create_user(client):
    response = client.post(
        '/users/',
        json={
            'username': 'alice',
            'email': 'alice@exemple.com',
            'password': 'secret',
        },
    )
    assert response.status_code == HTTPStatus.CREATED
    assert response.json() == {
        'id': 1,
        'email': 'alice@exemple.com',
        'username': 'alice',
    }


def test_read_users(client, user, token):
    user_schema = UserPublic.model_validate(user).model_dump()
    response = client.get(
        '/users/',
        headers={'Authorization': f'Bearer {token}'},
    )
    assert response.status_code == HTTPStatus.OK
    assert response.json() == {'users': [user_schema]}


def test_update_user(client, user, token):
    response = client.put(
        '/users/1',
        headers={'Authorization': f'Bearer {token}'},
        json={
            'username': 'bob',
            'email': 'bob@exemple.com',
            'password': 'secret',
        },
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {
        'id': 1,
        'email': 'bob@exemple.com',
        'username': 'bob',
    }


def test_delete_user(client, user, token):
    response = client.delete(
        f'/users/{user.id}',
        headers={'Authorization': f'Bearer {token}'},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {'message': 'User deleted successfully'}


def test_get_user_id(client, user, token):
    response = client.post(
        '/users/',
        json={
            'username': 'fausto',
            'email': 'fausto@example.com',
            'password': 'secret',
        },
    )
    user_id = response.json()['id']

    response = client.get(
        f'/users/{user_id}',
        headers={'Authorization': f'Bearer {token}'},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {
        'id': user_id,
        'email': 'fausto@example.com',
        'username': 'fausto',
    }

    response_error = client.get(
        '/users/100', headers={'Authorization': f'Bearer {token}'}
    )

    assert response_error.status_code == HTTPStatus.NOT_FOUND
    assert response_error.json() == {'detail': 'User not found'}


def test_update_integrity_error(client, user, token):
    # Inserindo fausto
    client.post(
        '/users/',
        json={
            'username': 'fausto',
            'email': 'fausto@example.com',
            'password': 'secret',
        },
    )
    # Alterando o user das fixtures para gerar fausto
    response = client.put(
        f'/users/{user.id}',
        headers={'Authorization': f'Bearer {token}'},
        json={
            'username': 'fausto',
            'email': 'bob@example.com',
            'password': 'mynewpassword',
        },
    )
    assert response.status_code == HTTPStatus.CONFLICT
    assert response.json() == {'detail': 'User or email already exists'}


def test_create_user_integrity_error(client, user):
    client.post(
        '/users/',
        json={
            'username': 'Teste',
            'email': 'test@test.com',
            'password': 'secret',
        },
    )

    response_username = client.post(
        '/users/',
        json={
            'username': 'Teste',
            'email': 'test1@test.com',
            'password': 'secret',
        },
    )
    assert response_username.status_code == HTTPStatus.CONFLICT
    assert response_username.json() == {'detail': 'Username already exists'}

    response_email = client.post(
        '/users/',
        json={
            'username': 'Teste1',
            'email': 'test@test.com',
            'password': 'secret',
        },
    )
    assert response_email.status_code == HTTPStatus.CONFLICT
    assert response_email.json() == {'detail': 'Email already exists'}


def test_update_user_with_wrong_user(client, other_user, token):
    response = client.put(
        f'/users/{other_user.id}',
        headers={'Authorization': f'Bearer {token}'},
        json={
            'username': 'bob',
            'email': 'bob@exemple.com',
            'password': 'mynewpassword',
        },
    )
    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json() == {'detail': 'Not enough permitted'}


def test_delete_user_wrong_user(client, other_user, token):
    response = client.delete(
        f'/users/{other_user.id}',
        headers={'Authorization': f'Bearer {token}'},
    )
    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json() == {'detail': 'Not enough permitted'}
