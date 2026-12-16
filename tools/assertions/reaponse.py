from http import HTTPStatus

import allure
from httpx import Response

from clients.errors.errors_schema import ErrorResponseSchema
from tools.assertions.base import assert_status_code
from tools.assertions.errors import assert_error_response
from tools.json_schema import validate_json_schema
from tools.logger import get_logger

logger = get_logger('RESPONSE_ASSERT')

@allure.step('Полная проверка, что ответ сервера соответствует 401 Unauthorized')
def assert_response_401_unauthorized(response: Response):
    """
    Проверяет ответ сервера при отсутствии авторизации.

    Проверяет статус-код 401, тело ответа и его соответствие JSON-схеме ошибки.

    :param response: Ответ сервера.
    """
    logger.info('Полная проверка, что ответ сервера соответствует 401 Unauthorized')

    assert_status_code(response.status_code, HTTPStatus.UNAUTHORIZED)

    response_data = ErrorResponseSchema.model_validate_json(response.text)

    assert_error_response(response_data, "Not authenticated")

    validate_json_schema(response.json(), response_data.model_json_schema())