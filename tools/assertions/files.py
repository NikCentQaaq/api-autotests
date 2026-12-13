import allure

from clients.files.files_schema import CreateFileResponseSchema, CreateFileRequestSchema, FileSchema, \
    GetFileResponseSchema
from config import settings
from tools.assertions.base import assert_equal
from tools.logger import get_logger

logger = get_logger("FILES_ASSERTIONS")

@allure.step('Проверка ответа на создание файла')
def assert_create_file_response(request: CreateFileRequestSchema, response: CreateFileResponseSchema):
    """
    Проверяет, что ответ на создание файла соответствует запросу.

    :param request: Исходный запрос на создание файла.
    :param response: Ответ API с данными файла.
    :raises AssertionError: Если хотя бы одно поле не совпадает.
    """

    logger.info('Проверка ответа на создание файла')

    expected_url = f'{settings.http_client.client_url}static/{request.directory}/{request.filename}'

    assert_equal(str(response.file.url), expected_url, 'url')
    assert_equal(response.file.filename, request.filename, 'filename')
    assert_equal(response.file.directory, request.directory, 'directory')




@allure.step('Проверка Файла')
def assert_file(actual: FileSchema, expected: FileSchema):
    """
    Проверяет, что фактические данные файла соответствуют ожидаемым.

    :param actual: Фактические данные файла.
    :param expected: Ожидаемые данные файла.
    :raises AssertionError: Если хотя бы одно поле не совпадает.
    """

    logger.info('Проверка Файла')

    assert_equal(actual.id, expected.id, 'id')
    assert_equal(actual.url, expected.url, 'url')
    assert_equal(actual.filename, expected.filename, 'filename')
    assert_equal(actual.directory, expected.directory, 'directory')


@allure.step('Проверка ответа на получение файла')
def assert_get_file_response(get_response: GetFileResponseSchema, create_response: CreateFileResponseSchema):
    """
    Проверяет, что ответ на получение файла соответствует ответу на его создание.

    :param get_response: Ответ API при запросе данных файла.
    :param create_response: Ответ API при создании файла.
    :raises AssertionError: Если данные файла не совпадают.
    """

    logger.info('Проверка ответа на получение файла')
    assert_file(get_response.file, create_response.file)

