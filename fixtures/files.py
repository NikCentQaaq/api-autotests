from pydantic import BaseModel

from clients.files.files_client import FilesClient, get_files_client
import pytest

from clients.files.files_schema import CreateFileRequestSchema, CreateFileResponseSchema
from config import settings
from fixtures.users import UsersFixture



# В аргумент передается пользователь, полученный через фикстуру UserFixture (содержит всю инфу о пользователе)
#метод get_files_client создает клиент, уже настроенный для работы от имени данного пользователя
@pytest.fixture
def files_client(function_user: UsersFixture) -> FilesClient:
    return get_files_client(function_user.authentication_user)

class FileFixture(BaseModel):
    request: CreateFileRequestSchema
    response: CreateFileResponseSchema


@pytest.fixture
def function_file(files_client: FilesClient) -> FileFixture:
    request = CreateFileRequestSchema(upload_file=settings.test_data.image_png_file)
    response = files_client.create_file(request)

    return FileFixture(response=response, request=request)

