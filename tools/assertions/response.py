from http import HTTPStatus

import allure
from httpx import Response

from clients.errors.errors_schema import ErrorResponseSchema, ValidationErrorResponseSchema, ValidationErrorSchema
from tools.assertions.base import assert_status_code
from tools.assertions.errors import assert_error_response, assert_validation_error_response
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




@allure.step('Полная проверка, что ответ сервера с ошибкой 422 невалидного UUID')
def assert_response_422_invalid_user_uuid(
        response: Response,
        user_id: str,
        expected_message: str,
        expected_context: str
):
    """
       Проверяет ответ сервера при передаче невалидного UUID пользователя.

       Проверяет статус-код 422 Unprocessable Content, тип ошибки,
       расположение невалидного значения, сообщение и контекст ошибки.
       Также проверяет соответствие тела ответа JSON-схеме.

       :param response: Ответ сервера.
       :param user_id: Переданный невалидный идентификатор пользователя.
       :param expected_message: Ожидаемое сообщение об ошибке валидации.
       :param expected_context: Ожидаемое описание причины ошибки UUID.
       """
    logger.info(f'Проверка ответа сервера при передаче невалидного UUID: {user_id}')

    assert_status_code(response.status_code, HTTPStatus.UNPROCESSABLE_CONTENT)

    response_data = ValidationErrorResponseSchema.model_validate_json(response.text)

    expected_response = ValidationErrorResponseSchema(
        detail=[
            ValidationErrorSchema(
                type='uuid_parsing',
                loc=['path', 'user_id'],
                msg=expected_message,
                input=user_id,
                ctx={'error': expected_context}
            )
        ]
    )

    assert_validation_error_response(response_data, expected_response)
    validate_json_schema(response.json(), response_data.model_json_schema())



@allure.step('Полная проверка, что ответ сервера соответствует 404 User not found')
def assert_response_404_user_not_found(response: Response):
    """
    Проверяет ответ сервера при обращении к несуществующему пользователю.

    Проверяет статус-код 404 Not Found, текст ошибки
    и соответствие тела ответа JSON-схеме.

    :param response: Ответ сервера.
    """
    logger.info('Проверка ответа сервера: 404 User not found')

    assert_status_code(response.status_code, HTTPStatus.NOT_FOUND)

    response_data = ErrorResponseSchema.model_validate_json(response.text)

    assert_error_response(response_data, 'User not found')

    validate_json_schema(response.json(), response_data.model_json_schema())



@allure.step('Полная проверка, что ответ сервера соответствует 422 Unprocessable Content')
def assert_response_422_unprocessable_content(response: Response, expected_response: ValidationErrorResponseSchema):
    """
    Проверяет ответ сервера с ошибкой валидации входных данных.

    Проверяет статус-код 422 Unprocessable Content, сравнивает
    фактическую ошибку валидации с ожидаемой и проверяет
    соответствие тела ответа JSON-схеме.

    :param response: Ответ сервера.
    :param expected_response: Ожидаемая схема ответа с ошибкой валидации.
    """
    logger.info('Проверка ответа сервера: 422 Unprocessable Content')

    assert_status_code(response.status_code, HTTPStatus.UNPROCESSABLE_CONTENT)

    response_data = ValidationErrorResponseSchema.model_validate_json(response.text)

    assert_validation_error_response(response_data, expected_response)
    validate_json_schema(response.json(), response_data.model_json_schema())






@allure.step('Полная проверка, что ответ сервера соответствует 404 File not found')
def assert_response_404_file_not_found(response: Response):
    """
    Проверяет ответ сервера при обращении к несуществующему file.

    Проверяет статус-код 404 Not Found, текст ошибки
    и соответствие тела ответа JSON-схеме.

    :param response: Ответ сервера.
    """
    logger.info('Проверка ответа сервера: 404 File not found')

    assert_status_code(response.status_code, HTTPStatus.NOT_FOUND)

    response_data = ErrorResponseSchema.model_validate_json(response.text)
    print(response_data)

    assert_error_response(response_data, 'File not found')

    validate_json_schema(response.json(), response_data.model_json_schema())














@allure.step('Полная проверка, что ответ сервера с ошибкой 422 невалидного UUID')
def assert_response_422_invalid_file_uuid(
        response: Response,
        file_id: str,
        expected_message: str,
        expected_context: str
):
    """
       Проверяет ответ сервера при передаче невалидного UUID пользователя.

       Проверяет статус-код 422 Unprocessable Content, тип ошибки,
       расположение невалидного значения, сообщение и контекст ошибки.
       Также проверяет соответствие тела ответа JSON-схеме.

       :param response: Ответ сервера.
       :param file_id: Переданный невалидный идентификатор .
       :param expected_message: Ожидаемое сообщение об ошибке валидации.
       :param expected_context: Ожидаемое описание причины ошибки UUID.
       """
    logger.info(f'Проверка ответа сервера при передаче невалидного UUID: {file_id}')

    assert_status_code(response.status_code, HTTPStatus.UNPROCESSABLE_CONTENT)

    response_data = ValidationErrorResponseSchema.model_validate_json(response.text)

    expected_response = ValidationErrorResponseSchema(
        detail=[
            ValidationErrorSchema(
                type='uuid_parsing',
                loc=['path', 'file_id'],
                msg=expected_message,
                input=file_id,
                ctx={'error': expected_context}
            )
        ]
    )

    assert_validation_error_response(response_data, expected_response)
    validate_json_schema(response.json(), response_data.model_json_schema())

