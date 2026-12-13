import allure

from clients.courses.courses_schema import CreateCourseRequestSchema, CreateCourseResponseSchema, \
    GetCoursesResponseSchema, CourseSchema, GetCourseResponseSchema, UpdateCourseResponseSchema, \
    UpdateCourseRequestSchema
from tools.assertions.base import assert_equal, assert_length
from tools.assertions.files import assert_file
from tools.assertions.users import assert_user
from tools.logger import get_logger

logger = get_logger('COURSES_ASSERTIONS')


@allure.step('Проверка ответа на создание курса')
def assert_create_course_response(request: CreateCourseRequestSchema, response: CreateCourseResponseSchema):
    """
    Проверяет, что ответ на создание курса соответствует запросу.

    :param request: Исходный запрос на создание курса.
    :param response: Ответ API с данными курса.
    :raises AssertionError: Если хотя бы одно поле не совпадает.
    """

    logger.info('Проверка ответа на создание курса')

    assert_equal(response.course.title, request.title, 'title')
    assert_equal(response.course.max_score, request.max_score, 'max_score')
    assert_equal(response.course.min_score, request.min_score, 'min_score')
    assert_equal(response.course.description, request.description, 'description')
    assert_equal(response.course.estimated_time, request.estimated_time, 'estimated_time')

    assert_equal(response.course.preview_file.id, request.preview_file_id, 'preview_file_id')

    assert_equal(response.course.created_by_user.id, request.created_by_user_id, 'created_by_user_id')


@allure.step('Проверка курса')
def assert_course(actual: CourseSchema, expected: CourseSchema):
    """
    Проверяет, что фактические данные курса соответствуют ожидаемым.

    :param actual: Фактические данные курса.
    :param expected: Ожидаемые данные курса.
    :raises AssertionError: Если хотя бы одно поле не совпадает.
    """

    logger.info('Проверка курса')

    assert_equal(actual.id, expected.id, "id")
    assert_equal(actual.title, expected.title, "title")
    assert_equal(actual.max_score, expected.max_score, "max_score")
    assert_equal(actual.min_score, expected.min_score, "min_score")
    assert_equal(actual.description, expected.description, "description")
    assert_equal(actual.estimated_time, expected.estimated_time, "estimated_time")

    # Проверяем вложенные сущности
    assert_file(actual.preview_file, expected.preview_file)
    assert_user(actual.created_by_user, expected.created_by_user)


@allure.step('Проверка получения курса')
def assert_get_course_response(create_response: CreateCourseResponseSchema, get_response: GetCourseResponseSchema):
    """
    Проверка, что полученный курс соответствует ранее созданному.

    :param create_response: Ответ API при создании курса.
    :param get_response: Ответ API при получении курса.
    :raises AssertionError: Если данные полученного курса не совпадают с данными созданного курса.
    """
    logger.info('Проверка получения курса')

    assert_course(get_response.course, create_response.course)





@allure.step('Проверка обновления курса')
def assert_update_course_response(request: UpdateCourseRequestSchema, response: UpdateCourseResponseSchema):
    """
    Проверяет, что ответ на обновление курса соответствует данным из запроса.

    :param request: Исходный запрос на обновление курса.
    :param response: Ответ API с обновленными данными курса.
    :raises AssertionError: Если хотя бы одно поле не совпадает.
    """


    logger.info('Проверка обновления курса')

    if request.title is not None:
        assert_equal(response.course.title, request.title, "title")

    if request.max_score is not None:
        assert_equal(response.course.max_score, request.max_score, "max_score")

    if request.min_score is not None:
        assert_equal(response.course.min_score, request.min_score, "min_score")

    if request.description is not None:
        assert_equal(response.course.description, request.description, "description")

    if request.estimated_time is not None:
        assert_equal(response.course.estimated_time, request.estimated_time, "estimated_time")








@allure.step('Проверка получения списка курсов')
def assert_get_list_courses_response(
        get_courses_response: GetCoursesResponseSchema,
        create_course_responses: list[CreateCourseResponseSchema]
):
    """
    Проверяет, что ответ на получение списка курсов соответствует ответам на их создание.

    :param get_courses_response: Ответ API при запросе списка курсов.
    :param create_course_responses: Список API ответов при создании курсов.
    :raises AssertionError: Если данные курсов не совпадают.
    """

    logger.info('Проверка получения списка курсов')

    assert_length(get_courses_response.courses, create_course_responses, 'courses')

    for index, create_course_response in enumerate(create_course_responses):

        assert_course(get_courses_response.courses[index] ,create_course_response.course)