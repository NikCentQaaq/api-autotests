from http import HTTPStatus

import allure
import pytest
from allure_commons.types import Severity

from clients.files.files_client import FilesClient
from clients.files.files_schema import CreateFileRequestSchema, CreateFileResponseSchema, GetFileResponseSchema
from config import settings
from fixtures.files import FileFixture
from tools.allure_enum import AllureEpic, AllureFeature, AllureStory
from tools.assertions.base import assert_status_code
from tools.assertions.files import assert_create_file_response, assert_get_file_response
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

      #  get_response_data = GetFileResponseSchema.model_validate_json(get_response.text)
     # assert_file_not_found_response(get_response_data)
# !!!   ДОПИЛИТЬ ОТВЕТЫ ОШИБОК И ИХ ПРОВЕРКИ
       # validate_json_schema(get_response.json(), get_response_data.model_json_schema())

