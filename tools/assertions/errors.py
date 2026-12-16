from typing import Any

import allure

from clients.errors.errors_schema import ErrorResponseSchema,  ValidationErrorResponseSchema
from tools.assertions.base import assert_equal, assert_length
from tools.logger import get_logger

logger = get_logger('ERROR_ASSERTIONS')





@allure.step('Проверка ответа с обычной ошибкой')
def assert_error_response(response: ErrorResponseSchema, expected_message: str):
    """
    Функция для проверки внутренней ошибки. Например, ошибки 404 (File not found).

    :param response: Фактический ответ API.
    :param expected_message: Сообщение из Ожидаемого ответа API.
    :raises AssertionError: Если значения полей не совпадают.
    """
    logger.info('Проверка ответа с обычной ошибкой')

    assert_equal(response.details, expected_message, 'details')



@allure.step("Проверка ошибки валидации")
def assert_validation_error(actual: Any, expected: Any):
    """
    Проверяет, что объект ошибки валидации соответствует ожидаемому значению.

    :param actual: Фактическая ошибка.
    :param expected: Ожидаемая ошибка.
    :raises AssertionError: Если значения полей не совпадают.
    """
    logger.info("Проверка ошибки валидации")

    assert_equal(actual.type, expected.type, "type")
    assert_equal(actual.input, expected.input, "input")
    assert_equal(actual.context, expected.context, "context")
    assert_equal(actual.message, expected.message, "message")
    assert_equal(actual.location, expected.location, "location")





@allure.step('Проверка ответа с ошибкой валидации')
def assert_validation_error_response(
        actual: ValidationErrorResponseSchema,
        expected: ValidationErrorResponseSchema
):
    """
    Проверяет, что объект ответа API с ошибками валидации (`ValidationErrorResponseSchema`)
    соответствует ожидаемому значению.

    :param actual: Фактический ответ API.
    :param expected: Ожидаемый ответ API.
    :raises AssertionError: Если значения полей не совпадают.
    """
    logger.info('Проверка ответа с ошибкой валидации')

    assert_length(actual.details, expected.details, "details")

    for index, detail in enumerate(expected.details):
        assert_validation_error(actual.details[index], detail)
    # каждый dict из details будет проходить проверку по каждому своему полю