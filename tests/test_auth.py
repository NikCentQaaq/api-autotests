from http import HTTPStatus

import allure
import pytest

from clients.auth.auth_client import AuthenticationClient
from clients.auth.auth_schema import LoginRequestSchema, LoginResponseSchema
from clients.errors.errors_schema import ErrorResponseSchema, ValidationErrorResponseSchema, ValidationErrorSchema
from fixtures.users import UsersFixture
from tools.allure_enum import AllureEpic, AllureFeature, AllureStory
from tools.assertions.auth import assert_login_response
from tools.assertions.base import assert_status_code
from tools.assertions.errors import assert_error_response, assert_validation_error_response
from tools.faker import fake
from tools.json_schema import validate_json_schema
from tools.routes import APIRoutes


@pytest.mark.regression
@pytest.mark.authentication
@allure.epic(AllureEpic.LMS)
@allure.feature(AllureFeature.AUTHENTICATION)
class TestAuthentication:

    AUTH_URL = f"{APIRoutes.AUTHENTICATION}/login"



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





    """ --------------------------------------------------------------------------
                       НЕГАТИВНЫЕ ТЕСТЫ
    --------------------------------------------------------------------------- """


    @allure.title('Авторизация с некорректными данными')
    @pytest.mark.negative
    @allure.story(AllureStory.LOGIN)
    @pytest.mark.parametrize('email',
        [pytest.param('', id='empty email'),
         pytest.param('invalid-email', id='invalid email-format')])
    def test_login_with_invalid_email(
            self,
            email: str,
            auth_client: AuthenticationClient
    ):
        request = LoginRequestSchema(email=email)

        response = auth_client.login_api(request=request)

        assert_status_code(response.status_code, HTTPStatus.UNPROCESSABLE_CONTENT)

        response_data = ValidationErrorResponseSchema.model_validate_json(response.text)

        expected_response = ValidationErrorResponseSchema(
            details=[
                ValidationErrorSchema(
                    type='value_error',
                    location=['body', 'email'],
                    message='value is not a valid email address: An email address must have an @-sign.',
                    input=email,
                    context={
                        'reason': 'An email address must have an @-sign.'
                    }
                )
            ]
        )

        assert_validation_error_response(response_data, expected_response)
        validate_json_schema(response.json(), response_data.model_json_schema())




    @allure.title('Проверка авторизации с несуществующим email')
    @pytest.mark.negative
    @allure.story(AllureStory.LOGIN)
    def test_login_with_not_existing_email(self, auth_client:AuthenticationClient):

        request = LoginRequestSchema()
        response = auth_client.login_api(request=request)

        assert_status_code(response.status_code, HTTPStatus.UNAUTHORIZED)

        response_data = ErrorResponseSchema.model_validate_json(response.text)

        assert_error_response(response_data, "Invalid credentials")
        validate_json_schema(response.json(), response_data.model_json_schema())



    @allure.title('Проверка авторизации с неверным паролем')
    @pytest.mark.negative
    @allure.story(AllureStory.LOGIN)
    def test_login_with_invalid_password(
            self,
            auth_client: AuthenticationClient,
            function_user: UsersFixture
    ):
        request = LoginRequestSchema(email=function_user.email, password=f'{function_user.password}_wrong')

        response = auth_client.login_api(request=request)
        assert_status_code(response.status_code, HTTPStatus.UNAUTHORIZED)

        response_data = ErrorResponseSchema.model_validate_json(response.text)
        assert_error_response(response_data, "Invalid credentials")

        validate_json_schema(response.json(), response_data.model_json_schema())



    @allure.title('Проверка авторизации без обязательного поля')
    @pytest.mark.negative
    @allure.story(AllureStory.LOGIN)
    @pytest.mark.parametrize(
        'request_data, missing_field',
        [pytest.param({'password': fake.password()}, 'email', id='empty email'),
         pytest.param({'email': fake.email()}, 'password', id='empty password')])
    def test_login_without_required_field(
            self,
            request_data: dict,
            missing_field: str,
            auth_client: AuthenticationClient
    ):
        response = auth_client.login_api(request=request_data)

        assert_status_code(response.status_code, HTTPStatus.UNPROCESSABLE_CONTENT)

        response_data = ValidationErrorResponseSchema.model_validate_json(response.text)

        expected_response = ValidationErrorResponseSchema(
            details=[
                ValidationErrorSchema(
                    type='missing',
                    location=['body', missing_field],
                    message='Field required',
                    input= request_data
                )
            ]
        )
        assert_validation_error_response(response_data, expected_response)

        validate_json_schema(response.json(), response_data.model_json_schema())







