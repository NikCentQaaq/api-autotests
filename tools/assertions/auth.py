import allure

from clients.auth.auth_schema import LoginResponseSchema
from clients.users.users_schema import CreateUserRequestSchema, CreateUserResponseSchema
from tools.assertions.base import assert_equal, assert_is_true
from tools.logger import get_logger

logger = get_logger("AUTH_ASSERTIONS")



@allure.step('Проверка ответа аутентификации')
def assert_login_response(response: LoginResponseSchema):
    """
     Проверяет корректность ОТВЕТА ПРИ УСПЕШНОЙ АВТОРИЗАЦИИ.

     :param response: Объект ответа с токенами авторизации.
     :raises AssertionError: Если какое-либо из условий не выполняется.
     """
    logger.info('Проверка ответа аутентификации')
    # проверка token_type == "bearer"
    assert_equal(response.token.token_type, "bearer", "token_type")

    # Токены НЕ Пустые
    assert_is_true(response.token.access_token, "access_token")
    assert_is_true(response.token.refresh_token, "refresh_token")