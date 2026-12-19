from http import HTTPStatus

import allure
import pytest
from allure_commons.types import Severity

from clients.errors.errors_schema import ValidationErrorResponseSchema, ValidationErrorSchema
from clients.files.files_client import FilesClient
from clients.files.files_schema import CreateFileRequestSchema, CreateFileResponseSchema, GetFileResponseSchema
from config import settings
from fixtures.files import FileFixture
from tests.test_data.users import INVALID_UUID_CASES
from tools.allure_enum import AllureEpic, AllureFeature, AllureStory
from tools.assertions.base import assert_status_code
from tools.assertions.files import assert_create_file_response, assert_get_file_response
from tools.assertions.response import assert_response_422_unprocessable_content, assert_response_401_unauthorized, \
    assert_response_422_invalid_uuid, assert_response_404_not_found
from tools.faker import fake
from tools.json_schema import validate_json_schema


@pytest.mark.files
@pytest.mark.regression
@allure.epic(AllureEpic.LMS)
@allure.feature(AllureFeature.FILES)
class TestFile:




    @allure.title('Создание файла')
    @ allure.story(AllureStory.CREATE_ENTITY)
    @allure.severity(Severity.BLOCKER)
    def test_create_file(
            self,
            files_client: FilesClient
    ):

        request = CreateFileRequestSchema(upload_file=settings.test_data.image_png_file)

        response = files_client.create_file_api(request)

        response_data = CreateFileResponseSchema.model_validate_json(response.text)

        assert_status_code(response.status_code, HTTPStatus.OK)
        assert_create_file_response(response=response_data, request=request)

        validate_json_schema(response.json(), response_data.model_json_schema())





    @allure.title('Получение файла')
    @allure.story(AllureStory.GET_ENTITY)
    @allure.severity(Severity.BLOCKER)
    def test_get_file(
            self,
            files_client: FilesClient,
            function_file: FileFixture
    ):
        response = files_client.get_file_api(file_id=function_file.response.file.id)

        response_data = GetFileResponseSchema.model_validate_json(response.text)

        assert_status_code(response.status_code, HTTPStatus.OK)
        assert_get_file_response(response_data, function_file.response)

        validate_json_schema(response.json(), response_data.model_json_schema())



    @allure.title('Удаление файла')
    @allure.story(AllureStory.DELETE_ENTITY)
    @allure.severity(Severity.NORMAL)
    def test_delete_file(
            self,
            files_client: FilesClient,
            function_file: FileFixture
    ):
        delete_response = files_client.delete_file_api(file_id=function_file.response.file.id)
        assert_status_code(delete_response.status_code, HTTPStatus.OK)

        get_response = files_client.get_file_api(file_id=function_file.response.file.id)
        assert_status_code(get_response.status_code, HTTPStatus.NOT_FOUND)




    @allure.title('Создание файла с граничными значениями полей')
    @allure.story(AllureStory.CREATE_ENTITY)
    @allure.severity(Severity.NORMAL)
    @pytest.mark.parametrize('field, value',
                             [
                                 pytest.param('filename', 'a', id='filename minimum'),
                                 pytest.param('directory', 'a', id='directory minimum'),

                                 pytest.param('filename', 'a' * 250, id='filename maximum'),
                                 pytest.param('directory', 'a' * 250, id='directory maximum'),
                             ])
    def test_create_file_with_valid_data(
            self,
            files_client: FilesClient,
            field: str,
            value: str
    ):
        request = CreateFileRequestSchema(
            upload_file=settings.test_data.image_png_file
        ).model_copy(update={field: value})
        # Создание копии существующей модели
        # update - замена значение поля при создании копии

        response = files_client.create_file_api(request)

        response_data = CreateFileResponseSchema.model_validate_json(response.text)

        assert_status_code(response.status_code, HTTPStatus.OK)

        assert_create_file_response(response=response_data, request=request)

        validate_json_schema(response.json(), response_data.model_json_schema())













    """ --------------------------------------------------------------------------
                       НЕГАТИВНЫЕ ТЕСТЫ
    --------------------------------------------------------------------------- """

    @allure.title('Получение файла с невалидным ID')
    @allure.story(AllureStory.GET_ENTITY)
    @allure.severity(Severity.NORMAL)
    @pytest.mark.parametrize('file_id, expected_message, expected_context', INVALID_UUID_CASES)
    def test_get_file_invalid_id(
            self,
            files_client: FilesClient,
            file_id: str,
            expected_message: str,
            expected_context: str
    ):

        response = files_client.get_file_api(file_id=file_id)
        assert_response_422_invalid_uuid(response=response,entity_id_field='file_id', entity_id=file_id, expected_message=expected_message, expected_context=expected_context)





    @allure.title('Удаление файла с невалидным ID')
    @allure.story(AllureStory.DELETE_ENTITY)
    @allure.severity(Severity.NORMAL)
    @pytest.mark.parametrize('file_id, expected_message, expected_context', INVALID_UUID_CASES)
    def test_delete_file_invalid_uuid(
            self,
            files_client: FilesClient,
            file_id: str,
            expected_message: str,
            expected_context: str
    ):
        response = files_client.delete_file_api(file_id=file_id)
        assert_response_422_invalid_uuid(response=response, entity_id_field='file_id', entity_id=file_id,
                                         expected_message=expected_message, expected_context=expected_context)

    @allure.title('Создание файла без обязательного файла')
    @allure.story(AllureStory.CREATE_ENTITY)
    @allure.severity(Severity.NORMAL)
    def test_create_file_without_upload_file(
            self,
            files_client: FilesClient
    ):
        response = files_client.create_file_api(
            request={
                'filename': 'test.png',
                'directory': 'tests'
            }
        )

        expected_response = ValidationErrorResponseSchema(
            details=[
                ValidationErrorSchema(
                    type='missing',
                    input=None,
                    context=None,
                    message='Field required',
                    location=['body', 'upload_file']
                )
            ]
        )
        assert_response_422_unprocessable_content(response, expected_response)




    @allure.title('Получение файла без авторизации')
    @allure.story(AllureStory.GET_ENTITY)
    @allure.severity(Severity.CRITICAL)
    def test_get_file_without_authorization(
            self,
            unauth_file_client: FilesClient,
            function_file: FileFixture
    ):
        response = unauth_file_client.get_file_api(file_id=function_file.file_id)

        assert_response_401_unauthorized(response)


    @allure.title('Создание файла без авторизации')
    @allure.story(AllureStory.CREATE_ENTITY)
    @allure.severity(Severity.CRITICAL)
    def test_post_file_without_authorization(
            self,
            unauth_file_client: FilesClient,
    ):
        request = CreateFileRequestSchema(upload_file=settings.test_data.image_png_file)
        response = unauth_file_client.create_file_api(request=request)

        assert_response_401_unauthorized(response)


    @allure.title('Удаление файла без авторизации')
    @allure.story(AllureStory.DELETE_ENTITY)
    @allure.severity(Severity.CRITICAL)
    def test_delete_file_without_authorization(
            self,
            unauth_file_client: FilesClient,
            function_file: FileFixture
    ):
        response = unauth_file_client.delete_file_api(file_id=function_file.file_id)
        assert_response_401_unauthorized(response)





    @allure.title('Создание файла с пустым именем')
    @allure.story(AllureStory.CREATE_ENTITY)
    @allure.severity(Severity.NORMAL)
    def test_create_file_with_empty_filename(
            self,
            files_client: FilesClient
    ):
        response = files_client.create_file_api(
            request={
                'filename': '',
                'directory': 'tests',
                'upload_file': settings.test_data.image_png_file
            }
        )

        expected_response = ValidationErrorResponseSchema(
            details=[
                ValidationErrorSchema(
                    type='string_too_short',
                    input='',
                    context={'min_length': 1},
                    message='String should have at least 1 character',
                    location=['body', 'filename']
                )
            ]
        )

        assert_response_422_unprocessable_content(response, expected_response)


    @allure.title('Создание файла с пустой директорией')
    @allure.story(AllureStory.CREATE_ENTITY)
    @allure.severity(Severity.NORMAL)
    def test_create_file_with_empty_directory(
            self,
            files_client: FilesClient
    ):
        response = files_client.create_file_api(
            request={
                'filename': 'test.png',
                'directory': '',
                'upload_file': settings.test_data.image_png_file
            }
        )

        expected_response = ValidationErrorResponseSchema(
            details=[
                ValidationErrorSchema(
                    type='string_too_short',
                    input='',
                    context={'min_length': 1},
                    message='String should have at least 1 character',
                    location=['body', 'directory']
                )
            ]
        )
        assert_response_422_unprocessable_content(response, expected_response)




    @allure.title('Создание файла с именем длиннее допустимого')
    @allure.story(AllureStory.CREATE_ENTITY)
    @allure.severity(Severity.NORMAL)
    def test_create_file_with_too_long_filename(
            self,
            files_client: FilesClient
    ):
        filename = 'a' * 256

        response = files_client.create_file_api(
            request={
                'filename': filename,
                'directory': 'tests',
                'upload_file': settings.test_data.image_png_file
            }
        )

        expected_response = ValidationErrorResponseSchema(
            details=[
                ValidationErrorSchema(
                    type='string_too_long',
                    input=filename,
                    context={'max_length': 255},
                    message='String should have at most 255 characters',
                    location=['body', 'filename']
                )
            ]
        )
        assert_response_422_unprocessable_content(response, expected_response)




    @allure.title('Создание файла с директорией длиннее допустимой')
    @allure.story(AllureStory.CREATE_ENTITY)
    @allure.severity(Severity.NORMAL)
    def test_create_file_with_too_long_directory(
            self,
            files_client: FilesClient
    ):
        directory = 'a' * 1025

        response = files_client.create_file_api(
            request={
                'filename': 'test.png',
                'directory': directory,
                'upload_file': settings.test_data.image_png_file
            }
        )

        expected_response = ValidationErrorResponseSchema(
            details=[
                ValidationErrorSchema(
                    type='string_too_long',
                    input=directory,
                    context={'max_length': 1024},
                    message='String should have at most 1024 characters',
                    location=['body', 'directory']
                )
            ]
        )

        assert_response_422_unprocessable_content(response, expected_response)





    @allure.title('Получение несуществующего файла')
    @allure.story(AllureStory.GET_ENTITY)
    @allure.severity(Severity.NORMAL)
    def test_get_file_not_exist_id(
            self,
            files_client: FilesClient
    ):

        response = files_client.get_file_api(file_id=fake.uuid4())

        assert_response_404_not_found(response=response, expected_message='File not found')




    @allure.title('Удаление несуществующего файла')
    @allure.story(AllureStory.DELETE_ENTITY)
    @allure.severity(Severity.NORMAL)
    def test_delete_file_not_exist_id(
            self,
            files_client: FilesClient
    ):
        response = files_client.delete_file_api(file_id=fake.uuid4())
        assert_response_404_not_found(response=response, expected_message='File not found')


    @allure.title('Повторное удаление файла')
    @allure.story(AllureStory.DELETE_ENTITY)
    @allure.severity(Severity.NORMAL)
    def test_repeat_delete_file(
            self,
            another_file_client: FilesClient,
            deleted_file: FileFixture
    ):
        response = another_file_client.delete_file_api(deleted_file.file_id)

        assert_response_404_not_found(response=response, expected_message='File not found')









