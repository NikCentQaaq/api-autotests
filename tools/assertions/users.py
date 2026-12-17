


import allure
from clients.users.users_schema import CreateUserRequestSchema, CreateUserResponseSchema, GetUserResponseSchema, \
    UserSchema, UpdateUserRequestSchema, UpdateUserResponseSchema
from tools.assertions.base import assert_equal
from tools.logger import get_logger

logger = get_logger("USERS_ASSERTIONS")

@allure.step("Проверка ответа на создание пользователя")
def assert_create_user_response(request: CreateUserRequestSchema, response: CreateUserResponseSchema):
    """
    Проверяет, что ответ на создание пользователя соответствует запросу.

    :param request: Исходный запрос на создание пользователя.
    :param response: Ответ API с данными пользователя.
    :raises AssertionError: Если хотя бы одно поле не совпадает.
    """
    logger.info("Проверка ответа на создание пользователя")

    assert_equal(response.user.email, request.email, "email")
    assert_equal(response.user.last_name, request.last_name, "last_name")
    assert_equal(response.user.first_name, request.first_name, "first_name")
    assert_equal(response.user.middle_name, request.middle_name, "middle_name")





@allure.step("Проверка Пользователя")
def assert_user(actual: UserSchema, expected: UserSchema):
    """
    Проверяет, что фактические данные пользователя соответствуют ожидаемым.

    :param actual: Фактические данные пользователя.
    :param expected: Ожидаемые данные пользователя.
    :raises AssertionError: Если хотя бы одно поле не совпадает.
    """
    logger.info("Проверка Пользователя")

    assert_equal(actual.id, expected.id, "id")
    assert_equal(actual.email, expected.email, "email")
    assert_equal(actual.last_name, expected.last_name, "last_name")
    assert_equal(actual.first_name, expected.first_name, "first_name")
    assert_equal(actual.middle_name, expected.middle_name, "middle_name")




@allure.step("Проверка ответа на получение пользователя")
def assert_get_user_response(
        get_user_response: GetUserResponseSchema,
        create_user_response: CreateUserResponseSchema | UpdateUserResponseSchema
):
    """
    Проверяет, что ОТВЕТ НА GET пользователя соответствует ОТВЕТУ НА ЕГО СОЗДАНИЕ.

    :param get_user_response: Ответ API при запросе данных пользователя.
    :param create_user_response: Ответ API при создании пользователя.
    :raises AssertionError: Если данные пользователя не совпадают.
    """
    logger.info("Проверка ответа на получение пользователя")
    assert_user(get_user_response.user, create_user_response.user)



@allure.step("Проверка ответа на обновление пользователя")
def assert_update_user_response(
        response: UpdateUserResponseSchema,
        request: UpdateUserRequestSchema
):
    """
      Проверяет, что ответ на обновление пользователя соответствует переданным в запросе данным.

      :param response: Ответ API с обновлёнными данными пользователя.
      :param request: Исходный запрос на обновление пользователя.
      :raises AssertionError: Если хотя бы одно обновлённое поле не совпадает.
      """
    if request.email:
        assert_equal(response.user.email, request.email, "email")

    if request.last_name:
        assert_equal(response.user.last_name, request.last_name, "last_name")

    if request.first_name:
        assert_equal(response.user.first_name, request.first_name, "first_name")

    if request.middle_name:
        assert_equal(response.user.middle_name, request.middle_name, "middle_name")
