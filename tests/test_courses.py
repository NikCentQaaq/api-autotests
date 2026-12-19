from http import HTTPStatus

import allure
import pytest
from allure_commons.types import Severity

from clients.courses.courses_client import CoursesClient
from clients.courses.courses_schema import CreateCourseRequestSchema, CreateCourseResponseSchema, GetCoursesQuerySchema, \
    GetCoursesResponseSchema, GetCourseResponseSchema, UpdateCourseRequestSchema, UpdateCourseResponseSchema
from fixtures.courses import CourseFixture
from fixtures.files import function_file, FileFixture
from fixtures.users import UsersFixture
from tests.test_data.users import INVALID_UUID_CASES
from tools.allure_enum import AllureStory, AllureEpic, AllureFeature
from tools.assertions.base import assert_status_code
from tools.assertions.courses import assert_create_course_response, assert_get_list_courses_response, \
    assert_get_course_response, assert_update_course_response
from tools.assertions.response import  assert_response_422_invalid_uuid
from tools.json_schema import validate_json_schema

@pytest.mark.courses
@pytest.mark.regression
@allure.epic(AllureEpic.LMS)
@allure.feature(AllureFeature.COURSES)
class TestCourses:



    @allure.title('Создание курса')
    @allure.story(AllureStory.CREATE_ENTITY)
    @allure.severity(Severity.BLOCKER)
    def test_create_course(
            self,
            courses_client: CoursesClient,
            function_file: FileFixture,
            function_user: UsersFixture
    ):

        request = CreateCourseRequestSchema(
            previewFileId=function_file.response.file.id,
            createdByUserId=function_user.response.user.id
        )
        response = courses_client.create_course_api(request)

        response_data = CreateCourseResponseSchema.model_validate_json(response.text)

        assert_status_code(response.status_code, HTTPStatus.OK)
        assert_create_course_response(response=response_data, request=request)

        validate_json_schema(response.json(), response_data.model_json_schema())



    @allure.title('Получение списка курсов')
    @allure.story(AllureStory.GET_ENTITIES)
    @allure.severity(Severity.BLOCKER)
    def test_get_all_courses(
            self,
            courses_client: CoursesClient,
            function_user: UsersFixture,
            function_course: CourseFixture
    ):

        query_param = GetCoursesQuerySchema(user_id=function_user.response.user.id)
        response = courses_client.get_courses_api(query_param)

        response_data = GetCoursesResponseSchema.model_validate_json(response.text)

        assert_status_code(response.status_code, HTTPStatus.OK)
        assert_get_list_courses_response(get_courses_response=response_data, create_course_responses=[function_course.response])

        validate_json_schema(response.json(), response_data.model_json_schema())



    @allure.title('Получение курса по id')
    @allure.story(AllureStory.GET_ENTITIES)
    @allure.severity(Severity.BLOCKER)
    def test_get_course_by_id(
            self,
            courses_client: CoursesClient,
            function_course: CourseFixture
    ):

        response = courses_client.get_course_api(course_id=function_course.response.course.id)

        response_data = GetCourseResponseSchema.model_validate_json(response.text)

        assert_status_code(response.status_code, HTTPStatus.OK)
        assert_get_course_response(get_response=response_data, create_response=function_course.response)

        validate_json_schema(response.json(), response_data.model_json_schema())





    @allure.title('Обновление курса')
    @allure.story(AllureStory.UPDATE_ENTITY)
    @allure.severity(Severity.CRITICAL)
    @pytest.mark.parametrize(
        'exclude_fields',
        [
            pytest.param([], id='update-all-fields'),
            pytest.param(['title'], id='without-title'),
            pytest.param(['max_score'], id='without-max-score'),
            pytest.param(['min_score'], id='without-min-score'),
            pytest.param(['description'], id='without-description'),
            pytest.param(['estimated_time'], id='without-estimated-time'),
            pytest.param(['title', 'description'], id='without-title-and-description'),
            pytest.param(
                ['max_score', 'min_score', 'estimated_time'],
                id='without-scores-and-estimated-time'
            ),
        ]
    )
    def test_update_field_course(
            self,
            courses_client: CoursesClient,
            function_course: CourseFixture,
            exclude_fields: list[str]
    ):

        request_data = {}

        for field in exclude_fields:
            request_data[field] = None

        request = UpdateCourseRequestSchema(**request_data)
        # распаковка словаря, где из параметризации передаются поля none, которые не обновятся


        response = courses_client.update_course_api(course_id=function_course.response.course.id, request=request)

        response_data = UpdateCourseResponseSchema.model_validate_json(response.text)

        assert_status_code(response.status_code, HTTPStatus.OK)
        assert_update_course_response(request=request, response=response_data)

        validate_json_schema(response.json(), response_data.model_json_schema())

    @allure.title('Удаление курса')
    @allure.story(AllureStory.DELETE_ENTITY)
    @allure.severity(Severity.NORMAL)
    def test_delete_course(
            self,
            courses_client: CoursesClient,
            function_course: CourseFixture
    ):
        delete_response = courses_client.delete_course_api(course_id=function_course.response.course.id)

        assert_status_code(delete_response.status_code, HTTPStatus.OK)

        get_response = courses_client.get_course_api(course_id=function_course.response.course.id)
        assert_status_code(get_response.status_code, HTTPStatus.NOT_FOUND)








    """ --------------------------------------------------------------------------
                       НЕГАТИВНЫЕ ТЕСТЫ
    --------------------------------------------------------------------------- """


    @pytest.mark.parametrize('course_id, expected_message, expected_context', INVALID_UUID_CASES)
    def test_get_course_invalid_id(
            self,
            courses_client: CoursesClient,
            course_id: str,
            expected_message: str,
            expected_context: str
    ):
        response = courses_client.get_course_api(course_id=course_id)

        assert_response_422_invalid_uuid(response=response,entity_id_field='course_id', entity_id=course_id, expected_message=expected_message, expected_context=expected_context)


















"""
невалидный id
невалидные данные, граничные значения 
БЕЗ авторизации 
"""




