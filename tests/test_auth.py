from http import HTTPStatus

import allure
import pytest

from clients.auth.auth_client import AuthenticationClient
from clients.auth.auth_schema import LoginRequestSchema, LoginResponseSchema
from fixtures.users import UsersFixture
from tools.allure_enum import AllureEpic, AllureFeature, AllureStory
from tools.assertions.auth import assert_login_response
from tools.assertions.base import assert_status_code
from tools.json_schema import validate_json_schema


@pytest.mark.regression
@pytest.mark.authentication
@allure.epic(AllureEpic.LMS)
@allure.feature(AllureFeature.AUTHENTICATION)
class TestAuthentication:

    @allure.title('Авторизация с корректными email и паролем')
    @allure.story(AllureStory.LOGIN)
    def test_success_login(
            self,
            function_user: UsersFixture,
            auth_client: AuthenticationClient
    ):
        request = LoginRequestSchema(email=function_user.email, password=function_user.password)

        response = auth_client.login_api(request=request)

        response_data = LoginResponseSchema.model_validate_json(response.text)

        assert_status_code(response.status_code, HTTPStatus.OK)
        assert_login_response(response_data)

        validate_json_schema(response.json(), response_data.model_json_schema())

