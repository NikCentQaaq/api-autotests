from http import HTTPStatus

import allure
import pytest
from allure_commons.types import Severity

from clients.users.private_users_client import PrivateUsersClient
from clients.users.users_schema import CreateUserRequestSchema, CreateUserResponseSchema, GetUserResponseSchema, \
    UpdateUserRequestSchema, UpdateUserResponseSchema
from fixtures.users import UsersFixture
from tools.allure_enum import AllureEpic, AllureFeature, AllureStory
from tools.assertions.base import assert_status_code
from tools.assertions.users import assert_create_user_response, assert_get_user_response, assert_update_user_response
from tools.json_schema import validate_json_schema



@pytest.mark.users
@pytest.mark.regression
@allure.epic(AllureEpic.LMS)
@allure.feature(AllureFeature.USERS)
@allure.title('Создание пользователя')
@allure.severity(Severity.BLOCKER)
class TestUsers:

    @allure.title('Создание пользователя')
    @allure.story(AllureStory.CREATE_ENTITY)
    @allure.severity(Severity.BLOCKER)
    def test_create_user(self, public_users_client):

        request = CreateUserRequestSchema()

        response = public_users_client.create_user_api(request)

        response_data = CreateUserResponseSchema.model_validate_json(response.text)

        assert_status_code(response.status_code, HTTPStatus.OK)
        assert_create_user_response(request, response_data)

        validate_json_schema(response.json(), response_data.model_json_schema())



    @allure.title('Получение данных текущего пользователя')
    @allure.severity(Severity.CRITICAL)
    @allure.story(AllureStory.GET_ENTITY)
    def test_user_get_me(
            self,
            function_user: UsersFixture,
            private_users_client: PrivateUsersClient
    ):

        response = private_users_client.get_user_me_api()

        response_data = GetUserResponseSchema.model_validate_json(response.text)

        assert_status_code(response.status_code, HTTPStatus.OK)
        assert_get_user_response(create_user_response=function_user.response, get_user_response=response_data)

        validate_json_schema(response.json(), response_data.model_json_schema())


    @allure.title('Получение данных пользователя по id {function_user.user_id}')
    @allure.severity(Severity.CRITICAL)
    @allure.story(AllureStory.GET_ENTITY)
    def test_get_user_by_id(
            self,
            private_users_client: PrivateUsersClient,
            function_user: UsersFixture
    ):
        response = private_users_client.get_user_api(user_id=function_user.user_id)

        response_data = GetUserResponseSchema.model_validate_json(response.text)

        assert_status_code(response.status_code, HTTPStatus.OK)
        assert_get_user_response(create_user_response=function_user.response, get_user_response=response_data)

        validate_json_schema(response.json(), response_data.model_json_schema())



    @allure.title('Обновление всех данных пользователя')
    @allure.severity(Severity.CRITICAL)
    @allure.story(AllureStory.UPDATE_ENTITY)
    def test_update_user_all_fields(
            self,
            function_user: UsersFixture,
            private_users_client: PrivateUsersClient
    ):

        request = UpdateUserRequestSchema()
        response = private_users_client.update_user_api(user_id=function_user.user_id, request=request)

        response_data = UpdateUserResponseSchema.model_validate_json(response.text)

        assert_status_code(response.status_code, HTTPStatus.OK)
        assert_update_user_response(response=response_data, request=request)

        validate_json_schema(response.json(), response_data.model_json_schema())


    @allure.title('Обновление одного поля пользователя')
    @allure.severity(Severity.CRITICAL)
    @allure.story(AllureStory.UPDATE_ENTITY)
    @pytest.mark.parametrize('update_data',
                             [pytest.param(UpdateUserRequestSchema(email=None, lastName=None, firstName=None), id='Обновление поля middle_name'),
                             pytest.param(UpdateUserRequestSchema(email=None, lastName=None, middleName=None), id='Обновление поля first_name'),
                             pytest.param(UpdateUserRequestSchema(email=None, firstName=None, middleName=None), id='Обновление поля last_name'),
                             pytest.param(UpdateUserRequestSchema(lastName=None, firstName=None, middleName=None), id='Обновление поля email')])
    def test_update_user_one_field(
            self,
            function_user: UsersFixture,
            private_users_client: PrivateUsersClient,
            update_data: UpdateUserRequestSchema
    ):
        response = private_users_client.update_user_api(user_id=function_user.user_id, request=update_data)

        response_data = UpdateUserResponseSchema.model_validate_json(response.text)

        assert_status_code(response.status_code, HTTPStatus.OK)
        assert_update_user_response(response=response_data, request=update_data)

        validate_json_schema(response.json(), response_data.model_json_schema())



    @allure.title('Удаление пользователя')
    @allure.severity(Severity.CRITICAL)
    @allure.story(AllureStory.DELETE_ENTITY)
    def test_delete_user(
            self,
            private_users_client: PrivateUsersClient,
            function_user: UsersFixture,
            another_private_users_client: PrivateUsersClient
    ):
        response = private_users_client.delete_user_api(user_id=function_user.user_id)

        assert_status_code(response.status_code, HTTPStatus.OK)

        response_get = another_private_users_client.get_user_api(user_id=function_user.user_id)
        assert_status_code(response_get.status_code, HTTPStatus.NOT_FOUND) #404

















