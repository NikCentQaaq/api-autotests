from http import HTTPStatus

from pydantic import BaseModel

from clients.builder.public_builder import get_public_http_client
from clients.files.files_client import FilesClient, get_files_client
import pytest

from clients.files.files_schema import CreateFileRequestSchema, CreateFileResponseSchema
from clients.users.private_users_client import get_private_users_client
from config import settings
from fixtures.users import UsersFixture
from tools.assertions.base import assert_status_code


# В аргумент передается пользователь, полученный через фикстуру UserFixture (содержит всю инфу о пользователе)
#метод get_files_client создает клиент, уже настроенный для работы от имени данного пользователя
@pytest.fixture
def files_client(function_user: UsersFixture) -> FilesClient:
    return get_files_client(function_user.authentication_user)

class FileFixture(BaseModel):
    request: CreateFileRequestSchema
    response: CreateFileResponseSchema

    @property
    def file_id(self) -> str:  # Быстрый доступ к id из ответа на создание
        return self.response.file.id


@pytest.fixture
def function_file(files_client: FilesClient) -> FileFixture:
    request = CreateFileRequestSchema(upload_file=settings.test_data.image_png_file)
    response = files_client.create_file(request)

    return FileFixture(response=response, request=request)




"""
Создаем file_client с его методами, 
но билдер собирает http-client БЕЗ токена авторизации
Для негативных тестов 
"""
@pytest.fixture
def unauth_file_client() -> FilesClient:
    return FilesClient(client=get_public_http_client())




@pytest.fixture
def deleted_file(
        files_client: FilesClient,
        function_file:FileFixture
) -> FileFixture:

    response = files_client.delete_file_api(function_file.file_id)
    assert_status_code(response.status_code, HTTPStatus.OK)

    return function_file



@pytest.fixture
def another_file_client(another_user: UsersFixture) -> FilesClient:
    return get_files_client(another_user.authentication_user)

