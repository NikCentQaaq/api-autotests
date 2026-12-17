from http import HTTPStatus

import pytest
from pydantic import BaseModel, EmailStr

from clients.builder.private_builder import AuthenticationUserSchema
from clients.builder.public_builder import get_public_http_client
from clients.users.private_users_client import PrivateUsersClient, get_private_users_client
from clients.users.public_users_client import PublicUsersClient, get_public_users_client
from clients.users.users_schema import CreateUserResponseSchema, CreateUserRequestSchema
from tools.assertions.base import assert_status_code


# получить доступ и к запросу, и к ответу
class UsersFixture(BaseModel):
    request: CreateUserRequestSchema
    response: CreateUserResponseSchema

    @property
    def email(self) -> EmailStr:  # Быстрый доступ к email пользователя
        return self.request.email

    @property
    def password(self) -> str:  # Быстрый доступ к password пользователя
        return self.request.password


    @property
    def user_id(self) -> str: # Быстрый доступ к id пользователя из ответа на создание
        return self.response.user.id

    # Из двух значений инициируем Модель Pydantic. Можно просто передать ее для авторизации
    @property
    def authentication_user(self) -> AuthenticationUserSchema:
        return AuthenticationUserSchema(email=self.email, password=self.password)





@pytest.fixture
def public_users_client() -> PublicUsersClient:
    return get_public_users_client()


# СОЗДАНИЕ ПОЛЬЗОВАТЕЛЯ
@pytest.fixture
def function_user(public_users_client: PublicUsersClient) -> UsersFixture:
    request = CreateUserRequestSchema()
    response = public_users_client.create_user(request)

    return UsersFixture(response=response, request=request)


@pytest.fixture
def private_users_client(function_user: UsersFixture) -> PrivateUsersClient:
    return get_private_users_client(function_user.authentication_user)




# Для get запроса после удаления user
@pytest.fixture
def another_user(public_users_client: PublicUsersClient
) -> UsersFixture:
    request = CreateUserRequestSchema()
    response = public_users_client.create_user(request)

    return UsersFixture(response=response, request=request)


@pytest.fixture
def another_private_users_client(another_user: UsersFixture) -> PrivateUsersClient:
    return get_private_users_client(another_user.authentication_user)







"""
Создаем private_client с его методами, 
но билдер собирает http-client БЕЗ токена авторизации
Для негативных тестов 
"""
@pytest.fixture
def unauth_private_client() -> PrivateUsersClient:
    return PrivateUsersClient(client=get_public_http_client())




@pytest.fixture
def deleted_user(function_user: UsersFixture, private_users_client: PrivateUsersClient) -> UsersFixture:

    response = private_users_client.delete_user_api(user_id=function_user.user_id)
    assert_status_code(response.status_code, HTTPStatus.OK)

    return function_user


