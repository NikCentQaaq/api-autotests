from http import HTTPStatus
import allure
import pytest
from allure_commons.types import Severity

from clients.errors.errors_schema import ErrorResponseSchema, ValidationErrorResponseSchema, ValidationErrorSchema
from clients.users.private_users_client import PrivateUsersClient
from clients.users.public_users_client import PublicUsersClient
from clients.users.users_schema import CreateUserRequestSchema, CreateUserResponseSchema, GetUserResponseSchema, \
    UpdateUserRequestSchema, UpdateUserResponseSchema, UserSchema
from fixtures.users import UsersFixture
from tests.test_data.users import INVALID_UUID_CASES
from tools.allure_enum import AllureEpic, AllureFeature, AllureStory
from tools.assertions.base import assert_status_code
from tools.assertions.errors import assert_error_response, assert_validation_error_response
from tools.assertions.response import assert_response_401_unauthorized, assert_response_422_invalid_user_uuid, \
    assert_response_404_user_not_found
from tools.assertions.users import assert_create_user_response, assert_get_user_response, assert_update_user_response
from tools.faker import Fake, fake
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

    @allure.title('Создание пользователя с допустимой длиной поля')
    @allure.story(AllureStory.CREATE_ENTITY)
    @pytest.mark.parametrize(
        'field, value',
        [
            # Email
            # swagger 1-250 символов,
            # НО мы условно возьмем 5-250 (т.к. реальная валидация по маске *@*.*, что очевидно больше "мин. значения" в 1 символ
            pytest.param('email', 'a@b.c', id='email minimum valid length'),
            pytest.param('email', 'ab@b.co', id='email minimum valid length + 1'),
            pytest.param('email', fake.email_length(249), id='email maximum length - 1'),
            pytest.param('email', fake.email_length(250), id='email maximum length'),

            # Password
            # 1-250 символов
            pytest.param('password', 'p', id='password minimum length'),
            pytest.param('password', 'pa', id='password minimum length + 1'),
            pytest.param('password', fake.password(length=249), id='password maximum length - 1'),
            pytest.param('password', fake.password(length=250), id='password maximum length'),

            # Last_name 1-50
            pytest.param('lastName', fake.last_name(length=1), id='last name minimum length'),
            pytest.param('lastName', fake.last_name(length=2), id='last name minimum length + 1'),
            pytest.param('lastName', fake.last_name(length=49), id='last name maximum length - 1'),
            pytest.param('lastName', fake.last_name(length=50), id='last name maximum length'),

            # First_name 1-50
            pytest.param('firstName', fake.first_name(length=1), id='first name minimum length'),
            pytest.param('firstName', fake.first_name(length=2), id='first name minimum length + 1'),
            pytest.param('firstName', fake.first_name(length=49), id='first name maximum length - 1'),
            pytest.param('firstName', fake.first_name(length=50), id='first name maximum length'),

            # Middle_name 1-50
            pytest.param('middleName', fake.middle_name(length=1), id='middle name minimum length'),
            pytest.param('middleName', fake.middle_name(length=2), id='middle name minimum length + 1'),
            pytest.param('middleName', fake.middle_name(length=49), id='middle name maximum length - 1'),
            pytest.param('middleName', fake.middle_name(length=50), id='middle name maximum length')
        ]
    )
    def test_create_user_with_valid_field_length(
            self,
            field: str,
            value: str,
            public_users_client: PublicUsersClient
    ):
        request = CreateUserRequestSchema().model_dump(by_alias=True)
        request[field] = value

        response = public_users_client.create_user_api(request=request)

        assert_status_code(response.status_code, HTTPStatus.OK)

        response_data = CreateUserResponseSchema.model_validate_json(response.text)

        assert_create_user_response(request, response_data)

        validate_json_schema(response.json(), response_data.model_json_schema())










    """ --------------------------------------------------------------------------
                       НЕГАТИВНЫЕ ТЕСТЫ
    --------------------------------------------------------------------------- """


    @allure.title('Создание пользователя с уже существующим email')
    @pytest.mark.negative
    @allure.story(AllureStory.CREATE_ENTITY)
    def test_create_user_with_existing_email(
            self,
            function_user: UsersFixture,
            public_users_client: PublicUsersClient
    ):
        request = CreateUserRequestSchema(email=function_user.email)

        response = public_users_client.create_user_api(request=request)
        assert_status_code(response.status_code, HTTPStatus.FORBIDDEN)

        response_data = ErrorResponseSchema.model_validate_json(response.text)

        assert_error_response(response_data, f'User with email {function_user.email} already exists')

        validate_json_schema(response.json(), response_data.model_json_schema())





    @allure.title('Создание пользователя с некорректным email')
    @pytest.mark.negative
    @allure.story(AllureStory.CREATE_ENTITY)
    @pytest.mark.parametrize('email',
        [pytest.param('', id='empty email'),
         pytest.param('invalid_email', id='invalid email format')])
    def test_create_user_with_invalid_email(
            self,
            email: str,
            public_users_client: PublicUsersClient
    ):

        # парсим схему со случайными данными в СЛОВАРЬ
        request = CreateUserRequestSchema().model_dump(by_alias=True)
        # подменяем email на невалидный
        request['email'] = email

        response = public_users_client.create_user_api(request=request)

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




    @allure.title('Создание пользователя без передачи обязательного поля')
    @pytest.mark.negative
    @allure.story(AllureStory.CREATE_ENTITY)
    @pytest.mark.parametrize('missing_field',
        [pytest.param('email', id='without email'),
        pytest.param('password', id='without password'),
        pytest.param('lastName', id='without last name'),
        pytest.param('firstName', id='without first name'),
        pytest.param('middleName', id='without middle name')])
    def test_create_user_without_required_field(
            self,
            missing_field: str,
            public_users_client: PublicUsersClient
    ):

        request = CreateUserRequestSchema().model_dump(by_alias=True)
         # удаляем из словаря поле
        request.pop(missing_field)

        response = public_users_client.create_user_api(request=request)

        assert_status_code(response.status_code, HTTPStatus.UNPROCESSABLE_CONTENT)

        response_data = ValidationErrorResponseSchema.model_validate_json(response.text)

        expected_response = ValidationErrorResponseSchema(
            detail=[
                ValidationErrorSchema(
                    type='missing',
                    location=['body', missing_field],
                    message='Field required',
                    input=request
                )
            ]
        )
        assert_validation_error_response(response_data, expected_response)

        validate_json_schema(response.json(), response_data.model_json_schema())




    @allure.title('Создание пользователя с null в обязательном поле')
    @pytest.mark.negative
    @allure.story(AllureStory.CREATE_ENTITY)
    @pytest.mark.parametrize(
        'field',
        [pytest.param('email', id='null email'),
            pytest.param('password', id='null password'),
            pytest.param('lastName', id='null last name'),
            pytest.param('firstName', id='null first name'),
            pytest.param('middleName', id='null middle name')])
    def test_create_user_with_null_required_field(
            self,
            field: str,
            public_users_client: PublicUsersClient
    ):
        request = CreateUserRequestSchema().model_dump(by_alias=True)
        request[field] = None

        response = public_users_client.create_user_api(request=request)

        assert_status_code(response.status_code, HTTPStatus.UNPROCESSABLE_CONTENT)

        response_data = ValidationErrorResponseSchema.model_validate_json(response.text)

        expected_response = ValidationErrorResponseSchema(
            details=[
                ValidationErrorSchema(
                    type='string_type',
                    location=['body', field],
                    message='Input should be a valid string',
                    input=None
                )
            ]
        )
        assert_validation_error_response(response_data, expected_response)

        validate_json_schema(response.json(), response_data.model_json_schema())





    @allure.title('Создание пользователя с превышением максимальной длины поля')
    @allure.story(AllureStory.CREATE_ENTITY)
    @pytest.mark.parametrize(
        'field, value, max_len',
        [   # тест нижней границы (0) - отдельный тест на пустое поле !!!

            pytest.param('email', fake.email_length(251), 250, id='email maximum length + 1'),
            pytest.param('email', fake.email_length(300), 250,  id='long email'),

            pytest.param('password', fake.password(length=251), 250, id='password maximum length + 1'),
            pytest.param('password', fake.password(length=300), 250, id='long password'),

            pytest.param('lastName', fake.last_name(length=51), 50, id='last name maximum length + 1'),
            pytest.param('lastName', fake.last_name(length=75), 50, id='long'),

            pytest.param('firstName', fake.first_name(length=51), 50, id='first name maximum length + 1'),
            pytest.param('firstName', fake.first_name(length=75), 50, id='long first name'),

            pytest.param('middleName', fake.middle_name(length=51), 50, id='middle name maximum length + 1'),
            pytest.param('middleName', fake.middle_name(length=75), 50, id='middle name maximum length + 1')

        ]
    )
    @pytest.mark.xfail(reason='BUG: Отсутствует валидация длины полей')
    def test_create_user_with_maximum_field_length(
            self,
            field: str,
            value: str,
            max_len: int,
            public_users_client: PublicUsersClient
    ):  # Словарь из схемы
        request = CreateUserRequestSchema().model_dump(by_alias=True)
        # Подмена значения поля в словаре
        request[field] = value

        response = public_users_client.create_user_api(request=request)

        assert_status_code(response.status_code, HTTPStatus.UNPROCESSABLE_CONTENT)

        response_data = ValidationErrorResponseSchema.model_validate_json(response.text)

        expected_response = ValidationErrorResponseSchema(
            detail=[
                ValidationErrorSchema(
                    type='string_too_long',
                    loc=['body', field],
                    msg=f'String should have at most {max_len} characters',
                    input=value
                )
            ]
        )

        assert_validation_error_response(response_data, expected_response)

        validate_json_schema(response.json(), response_data.model_json_schema())








    @allure.title('Создание пользователя с некорректным типом данных')
    @pytest.mark.negative
    @allure.story(AllureStory.CREATE_ENTITY)
    @pytest.mark.parametrize(
        'field',
        [
            pytest.param('email', id='email'),
            pytest.param('password', id='password'),
            pytest.param('lastName', id='last name'),
            pytest.param('firstName', id='first name'),
            pytest.param('middleName', id='middle name'),
        ]
    )
    @pytest.mark.parametrize(
        'value',
        [
            pytest.param(12345, id='integer'),
            pytest.param(True, id='boolean'),
            pytest.param(['test'], id='list'),
            pytest.param({'value': 'test'}, id='object'),
        ]
    )
    def test_create_user_with_invalid_field_type(
            self,
            field: str,
            value,
            public_users_client: PublicUsersClient
    ):
        request = CreateUserRequestSchema().model_dump(by_alias=True)

        request[field] = value
        response = public_users_client.create_user_api(request=request)

        assert_status_code(response.status_code, HTTPStatus.UNPROCESSABLE_CONTENT)

        response_data = ValidationErrorResponseSchema.model_validate_json(response.text)


        expected_response = ValidationErrorResponseSchema(
            detail=[
                ValidationErrorSchema(
                    type='string_type',
                    loc=['body', field],
                    msg='Input should be a valid string',
                    input=value
                )
            ]
        )
        assert_validation_error_response(response_data, expected_response)

        validate_json_schema(response.json(), response_data.model_json_schema())



    @allure.title('Проверка получения текущего пользователя без авторизации')
    @allure.feature(AllureFeature.USERS)
    @allure.story(AllureStory.GET_ENTITY)
    def test_get_user_me_without_authentication(
            self,
            unauth_private_client: PrivateUsersClient
    ):
        response = unauth_private_client.get_user_me_api()
        assert_response_401_unauthorized(response)



    @allure.title('Проверка получения пользователя по ID без авторизации')
    @allure.feature(AllureFeature.USERS)
    @allure.story(AllureStory.GET_ENTITY)
    def test_get_user_without_authentication(
            self,
            unauth_private_client: PrivateUsersClient,
            function_user: UsersFixture
    ):
        response = unauth_private_client.get_user_api(user_id=function_user.user_id)
        assert_response_401_unauthorized(response)


    @allure.title('Проверка обновления пользователя без авторизации')
    @allure.feature(AllureFeature.USERS)
    @allure.story(AllureStory.UPDATE_ENTITY)
    def test_update_user_without_authentication(
            self,
            unauth_private_client: PrivateUsersClient,
            function_user: UsersFixture
    ):

        request = UpdateUserRequestSchema()

        response = unauth_private_client.update_user_api(user_id=function_user.user_id, request=request)
        assert_response_401_unauthorized(response)



    @allure.title('Проверка удаления пользователя без авторизации')
    @allure.feature(AllureFeature.USERS)
    @allure.story(AllureStory.DELETE_ENTITY)
    def test_delete_user_with_authentication(
            self,
            unauth_private_client: PrivateUsersClient,
            function_user: UsersFixture
    ):
        response = unauth_private_client.delete_user_api(user_id=function_user.user_id)
        assert_response_401_unauthorized(response)




 # ПАРАМЕТРИЗАЦИЮ ДОСТАЕМ ИЗ test_data.users !!!
    @allure.title('Получение пользователя с невалидным ID')
    @pytest.mark.negative
    @allure.story(AllureStory.GET_ENTITY)
    @pytest.mark.parametrize(
        'user_id, expected_message, expected_context',
        INVALID_UUID_CASES)
    def test_get_user_with_invalid_id(
            self,
            user_id: str,
            expected_message: str,
            expected_context: str,
            private_users_client: PrivateUsersClient
    ):
        response = private_users_client.get_user_api(user_id=user_id)

        assert_response_422_invalid_user_uuid(response, user_id, expected_message, expected_context)


    @allure.title('Обновление пользователя с невалидным ID')
    @pytest.mark.negative
    @allure.story(AllureStory.UPDATE_ENTITY)
    @pytest.mark.parametrize(
        'user_id, expected_message, expected_context',
        INVALID_UUID_CASES)
    def test_update_user_with_invalid_id(
            self,
            user_id: str,
            expected_message: str,
            expected_context: str,
            private_users_client: PrivateUsersClient
    ):

        request = UpdateUserRequestSchema()
        response = private_users_client.update_user_api(user_id=user_id, request=request)

        assert_response_422_invalid_user_uuid(response, user_id, expected_message, expected_context)

    @allure.title('Удаление пользователя с невалидным ID')
    @pytest.mark.negative
    @allure.story(AllureStory.DELETE_ENTITY)
    @pytest.mark.parametrize(
        'user_id, expected_message, expected_context',
        INVALID_UUID_CASES)
    def test_delete_user_with_invalid_id(
            self,
            user_id: str,
            expected_message: str,
            expected_context: str,
            private_users_client: PrivateUsersClient
    ):
        response = private_users_client.delete_user_api(user_id=user_id)

        assert_response_422_invalid_user_uuid(response, user_id, expected_message, expected_context)



    @allure.title('Получение несуществующего пользователя')
    @pytest.mark.negative
    @allure.story(AllureStory.GET_ENTITY)
    def test_get_user_not_exist_uuid(
            self,
            private_users_client: PrivateUsersClient
    ):

        response = private_users_client.get_user_api(user_id=fake.uuid4())
        assert_response_404_user_not_found(response)

    @allure.title('Обновление несуществующего пользователя')
    @pytest.mark.negative
    @pytest.mark.xfail(reason='BUG: возвращается 500 Internal Server Error вместо 404 Not Found')
    @allure.story(AllureStory.UPDATE_ENTITY)
    def test_update_user_not_exist_uuid(
            self,
            private_users_client: PrivateUsersClient
    ):

        request = UpdateUserRequestSchema()
        print(request.model_dump(by_alias=True, exclude_none=True))

        response = private_users_client.update_user_api(user_id=fake.uuid4(), request=request)
        assert_response_404_user_not_found(response)

    @allure.title('Удаление несуществующего пользователя')
    @pytest.mark.negative
    @allure.story(AllureStory.DELETE_ENTITY)
    @pytest.mark.xfail(reason='BUG: возвращается 200 OK вместо 404 Not Found')
    def test_delete_user_not_exist_uuid(
            self,
            private_users_client: PrivateUsersClient
    ):
        response = private_users_client.delete_user_api(user_id=fake.uuid4())
        assert_response_404_user_not_found(response)

    @allure.title('Повторное удаление пользователя')
    @pytest.mark.negative
    @allure.story(AllureStory.DELETE_ENTITY)
    @pytest.mark.xfail(reason='BUG: возвращается 200 OK вместо 404 Not Found')
    def test_repeated_delete_user(
            self,
            another_private_users_client: PrivateUsersClient,
            deleted_user: UsersFixture
    ):
        response = another_private_users_client.delete_user_api(user_id=deleted_user.user_id)
        assert_response_404_user_not_found(response)






    @allure.title('Обновление пользователя с некорректным email')
    @pytest.mark.negative
    @allure.story(AllureStory.UPDATE_ENTITY)
    @pytest.mark.parametrize(
        'email',
        [pytest.param('', id='empty email'),
         pytest.param('invalid_email', id='invalid email format')])
    def test_update_user_with_invalid_email(
            self,
            email: str,
            function_user: UsersFixture,
            private_users_client: PrivateUsersClient
    ):
        request = UpdateUserRequestSchema().model_dump(by_alias=True)
        request['email'] = email

        response = private_users_client.update_user_api( user_id=function_user.user_id,request=request)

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




    @allure.title('Обновление пользователя с некорректным типом данных')
    @pytest.mark.negative
    @allure.story(AllureStory.UPDATE_ENTITY)
    @pytest.mark.parametrize(
        'field',
        [
            pytest.param('email', id='email'),
            pytest.param('lastName', id='last name'),
            pytest.param('firstName', id='first name'),
            pytest.param('middleName', id='middle name')
        ]
    )
    @pytest.mark.parametrize(
        'value',
        [
            pytest.param(12345, id='integer'),
            pytest.param(True, id='boolean'),
            pytest.param(['test'], id='list'),
            pytest.param({'value': 'test'}, id='object')
        ]
    )
    def test_update_user_with_invalid_field_type(
            self,
            field: str,
            value,
            function_user: UsersFixture,
            private_users_client: PrivateUsersClient
    ):
        request = UpdateUserRequestSchema().model_dump(by_alias=True)
        request[field] = value

        response = private_users_client.update_user_api(
            user_id=function_user.user_id,
            request=request
        )

        assert_status_code(response.status_code, HTTPStatus.UNPROCESSABLE_CONTENT)

        response_data = ValidationErrorResponseSchema.model_validate_json(response.text)

        expected_response = ValidationErrorResponseSchema(
            details=[
                ValidationErrorSchema(
                    type='string_type',
                    location=['body', field],
                    message='Input should be a valid string',
                    input=value
                )
            ]
        )

        assert_validation_error_response(response_data, expected_response)
        validate_json_schema(response.json(), response_data.model_json_schema())



    @allure.title('Обновление пользователя с превышением максимальной длины поля')
    @pytest.mark.negative
    @allure.story(AllureStory.UPDATE_ENTITY)
    @pytest.mark.parametrize(
        'field, value, max_len',
        [
            # Email: максимум 250 символов
            pytest.param('email', fake.email_length(251), 250, id='email maximum length + 1'),
            pytest.param('email', fake.email_length(300), 250, id='long email'),

            # Last name: максимум 50 символов
            pytest.param('lastName', fake.last_name(length=51), 50, id='last name maximum length + 1'),
            pytest.param('lastName', fake.last_name(length=75), 50, id='long last name'),

            # First name: максимум 50 символов
            pytest.param('firstName', fake.first_name(length=51), 50, id='first name maximum length + 1'),
            pytest.param('firstName', fake.first_name(length=75), 50, id='long first name'),

            # Middle name: максимум 50 символов
            pytest.param('middleName', fake.middle_name(length=51), 50, id='middle name maximum length + 1'),
            pytest.param('middleName', fake.middle_name(length=75), 50, id='long middle name')
        ]
    )
    def test_update_user_with_maximum_field_length(
            self,
            field: str,
            value: str,
            max_len: int,
            function_user: UsersFixture,
            private_users_client: PrivateUsersClient
    ):
        request = UpdateUserRequestSchema().model_dump(by_alias=True)
        request[field] = value

        response = private_users_client.update_user_api(
            user_id=function_user.user_id,
            request=request
        )

        assert_status_code(response.status_code, HTTPStatus.UNPROCESSABLE_CONTENT)

        response_data = ValidationErrorResponseSchema.model_validate_json(response.text)

        expected_response = ValidationErrorResponseSchema(
            details=[
                ValidationErrorSchema(
                    type='string_too_long',
                    location=['body', field],
                    message=f'String should have at most {max_len} characters',
                    input=value
                )
            ]
        )

        assert_validation_error_response(response_data, expected_response)
        validate_json_schema(response.json(), response_data.model_json_schema())
































