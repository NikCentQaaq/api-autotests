from http import HTTPStatus
import allure
import pytest
from allure_commons.types import Severity

from clients.courses.courses_client import CoursesClient
from clients.courses.courses_schema import CreateCourseRequestSchema, CreateCourseResponseSchema, GetCoursesQuerySchema, \
    GetCoursesResponseSchema, GetCourseResponseSchema, UpdateCourseRequestSchema, UpdateCourseResponseSchema
from clients.errors.errors_schema import ValidationErrorResponseSchema, ValidationErrorSchema
from fixtures.courses import CourseFixture
from fixtures.files import function_file, FileFixture
from fixtures.users import UsersFixture
from tests.test_data.users import INVALID_UUID_CASES
from tools.allure_enum import AllureStory, AllureEpic, AllureFeature
from tools.assertions.base import assert_status_code
from tools.assertions.courses import assert_create_course_response, assert_get_list_courses_response, \
    assert_get_course_response, assert_update_course_response
from tools.assertions.response import assert_response_422_invalid_uuid, assert_response_404_not_found, \
    assert_response_422_unprocessable_content
from tools.faker import fake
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



    @allure.title('Получение курса с невалидным ID')
    @allure.severity(Severity.NORMAL)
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




    @allure.title('Обновление курса с невалидным ID')
    @allure.severity(Severity.NORMAL)
    @pytest.mark.parametrize('course_id, expected_message, expected_context', INVALID_UUID_CASES)
    def test_update_course_invalid_id(
            self,
            courses_client: CoursesClient,
            course_id: str,
            expected_message: str,
            expected_context: str
    ):
        request = UpdateCourseRequestSchema()
        response = courses_client.update_course_api(course_id=course_id, request=request)

        assert_response_422_invalid_uuid(response=response, entity_id_field='course_id', entity_id=course_id,
                                         expected_message=expected_message, expected_context=expected_context)




    @allure.title('Удаление курса с невалидным ID')
    @allure.severity(Severity.NORMAL)
    @pytest.mark.parametrize('course_id, expected_message, expected_context', INVALID_UUID_CASES)
    def test_delete_course_invalid_id(
            self,
            courses_client: CoursesClient,
            course_id: str,
            expected_message: str,
            expected_context: str
    ):
        response = courses_client.delete_course_api(course_id=course_id)

        assert_response_422_invalid_uuid(response=response, entity_id_field='course_id', entity_id=course_id,
                                         expected_message=expected_message, expected_context=expected_context)



    @allure.title('Получение несуществующего курса')
    @pytest.mark.negative
    @allure.story(AllureStory.GET_ENTITY)
    @allure.severity(Severity.NORMAL)
    def test_get_course_not_exist(
            self,
            courses_client: CoursesClient,
    ):
        response = courses_client.get_course_api(course_id=fake.uuid4())

        assert_response_404_not_found(response=response, expected_message='Course not found')

    @pytest.mark.xfail(reason='BUG: возвращается 500 Internal Server Error вместо 404 Not Found')
    @allure.title('Обновление несуществующего курса')
    @pytest.mark.negative
    @allure.story(AllureStory.UPDATE_ENTITY)
    @allure.severity(Severity.NORMAL)
    def test_update_course_not_exist(
            self,
            courses_client: CoursesClient,
    ):
        request = UpdateCourseRequestSchema()
        response = courses_client.update_course_api(course_id=fake.uuid4(), request=request)

        assert_response_404_not_found(response=response, expected_message='Course not found')



    @allure.title('Удаление несуществующего курса')
    @pytest.mark.negative
    @allure.story(AllureStory.DELETE_ENTITY)
    @allure.severity(Severity.NORMAL)
    def test_delete_course_not_exist(
            self,
            courses_client: CoursesClient,
    ):
        response = courses_client.delete_course_api(course_id=fake.uuid4())

        assert_response_404_not_found(response=response, expected_message='Course not found')




    @allure.title('Создание курса с пустым обязательным полем')
    @pytest.mark.negative
    @allure.story(AllureStory.CREATE_ENTITY)
    @allure.severity(Severity.NORMAL)
    @pytest.mark.parametrize('field', [
        pytest.param('title', id='empty title'),
        pytest.param('description', id='empty description'),
    ])
    def test_create_course_with_empty_required_field(
            self,
            courses_client: CoursesClient,
            function_file: FileFixture,
            function_user: UsersFixture,
            field: str
    ):
        request = CreateCourseRequestSchema(
            previewFileId=function_file.file_id, createdByUserId=function_user.user_id
        ).model_dump(by_alias=True)

        request[field] = ''

        response = courses_client.create_course_api(request=request)

        expected_response = ValidationErrorResponseSchema(
            detail=[
                ValidationErrorSchema(
                    type='string_too_short',
                    location=['body', field],
                    message='String should have at least 1 character',
                    input='',
                    context={'min_length': 1}
                )
            ]
        )

        assert_response_422_unprocessable_content(response=response, expected_response=expected_response)




    @allure.title('Создание курса без обязательного поля')
    @pytest.mark.negative
    @allure.story(AllureStory.CREATE_ENTITY)
    @allure.severity(Severity.NORMAL)
    @pytest.mark.parametrize(
        'missing_field',
        [
            pytest.param('title', id='without title'),
            pytest.param('description', id='without description'),
            pytest.param('previewFileId', id='without preview file id'),
            pytest.param('createdByUserId', id='without created by user id'),
        ]
    )
    def test_create_course_without_required_field(
            self,
            missing_field: str,
            courses_client: CoursesClient,
            function_file: FileFixture,
            function_user: UsersFixture
    ):
        request = CreateCourseRequestSchema(
            previewFileId=function_file.response.file.id,
            createdByUserId=function_user.response.user.id
        ).model_dump(by_alias=True)

        request.pop(missing_field)

        response = courses_client.create_course_api(request=request)

        expected_response = ValidationErrorResponseSchema(
            details=[
                ValidationErrorSchema(
                    type='missing',
                    location=['body', missing_field],
                    message='Field required',
                    input=request
                )
            ]
        )

        assert_response_422_unprocessable_content(response, expected_response)






    @allure.title('Создание курса с превышением максимальной длины поля')
    @pytest.mark.negative
    @allure.story(AllureStory.CREATE_ENTITY)
    @allure.severity(Severity.NORMAL)
    @pytest.mark.parametrize(
        'field, value, max_len',
        [
            pytest.param('title', 'a' * 251, 250, id='title maximum length + 1'),
            pytest.param('estimatedTime', 'a' * 51, 50, id='estimated time maximum length + 1'),
        ]
    )
    def test_create_course_with_maximum_field_length(
            self,
            field: str,
            value: str,
            max_len: int,
            courses_client: CoursesClient,
            function_file: FileFixture,
            function_user: UsersFixture
    ):
        request = CreateCourseRequestSchema(
            previewFileId=function_file.response.file.id,
            createdByUserId=function_user.response.user.id
        ).model_dump(by_alias=True)

        request[field] = value

        response = courses_client.create_course_api(request=request)

        expected_response = ValidationErrorResponseSchema(
            details=[
                ValidationErrorSchema(
                    type='string_too_long',
                    location=['body', field],
                    message=f'String should have at most {max_len} characters',
                    input=value,
                    context={'max_length': max_len}
                )
            ]
        )

        assert_response_422_unprocessable_content(response, expected_response)





    @allure.title('Создание курса с некорректным типом данных')
    @pytest.mark.negative
    @allure.story(AllureStory.CREATE_ENTITY)
    @allure.severity(Severity.NORMAL)
    @pytest.mark.parametrize(
        'field',
        [
            pytest.param('title', id='title'),
            pytest.param('description', id='description'),
            pytest.param('estimatedTime', id='estimated time'),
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
    def test_create_course_with_invalid_field_type(
            self,
            field: str,
            value,
            courses_client: CoursesClient,
            function_file: FileFixture,
            function_user: UsersFixture
    ):
        request = CreateCourseRequestSchema(
            previewFileId=function_file.response.file.id,
            createdByUserId=function_user.response.user.id
        ).model_dump(by_alias=True)

        request[field] = value

        response = courses_client.create_course_api(request=request)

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

        assert_response_422_unprocessable_content(response, expected_response)











"""
невалидный id ВНУТРИ previewFileId и createdByUserId !!!!


невалидные данные, граничные значения 
БЕЗ авторизации 
"""




