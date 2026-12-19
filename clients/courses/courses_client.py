import allure
from httpx import Response
from clients.api_client import APIClient
from clients.api_coverage import tracker
from clients.builder.private_builder import get_private_http_client, AuthenticationUserSchema
from clients.courses.courses_schema import GetCoursesQuerySchema, CreateCourseRequestSchema, CreateCourseResponseSchema, \
    UpdateCourseRequestSchema
from tools.routes import APIRoutes


class CoursesClient(APIClient):
    """
    Клиент для работы с /api/v1/courses
    """

    @tracker.track_coverage_httpx(APIRoutes.COURSES)
    @allure.step('Получение списка курсов')
    def get_courses_api(self, query: GetCoursesQuerySchema) -> Response:
        """
        Метод получения списка курсов.

        :param query: Словарь с userId.
        :return: Ответ от сервера в виде объекта httpx.Response
        """
        return self.get(APIRoutes.COURSES, params=query.model_dump(by_alias=True))


    @tracker.track_coverage_httpx(f"{APIRoutes.COURSES}/{{course_id}}")
    @allure.step('Получение курса по id {course_id}')
    def get_course_api(self, course_id: str) -> Response:
        """
        Метод получения курса.

        :param course_id: Идентификатор курса.
        :return: Ответ от сервера в виде объекта httpx.Response
        """
        return self.get(f"{APIRoutes.COURSES}/{course_id}")



    @tracker.track_coverage_httpx(APIRoutes.COURSES)
    @allure.step('Создание курса')
    def create_course_api(self, request: CreateCourseRequestSchema | dict) -> Response:
        """
        Метод создания курса.

        :param request: Словарь с title, maxScore, minScore, description, estimatedTime,
        previewFileId, createdByUserId.
        :return: Ответ от сервера в виде объекта httpx.Response
        """

        if isinstance(request, CreateCourseRequestSchema):
            request_data = request.model_dump(by_alias=True)

        else:
            request_data = request


        return self.post(APIRoutes.COURSES, json=request_data)




    def create_course(self, request: CreateCourseRequestSchema) -> CreateCourseResponseSchema:
        response = self.create_course_api(request)
        return response.json()

    @tracker.track_coverage_httpx(f"{APIRoutes.COURSES}/{{course_id}}")
    @allure.step('Обновление курса по id {course_id}')
    def update_course_api(self, course_id: str, request: UpdateCourseRequestSchema) -> Response:
        """
        Метод обновления курса.

        :param course_id: Идентификатор курса.
        :param request: Словарь с title, maxScore, minScore, description, estimatedTime.
        :return: Ответ от сервера в виде объекта httpx.Response
        """
        return self.patch(f"{APIRoutes.COURSES}/{course_id}", json=request.model_dump(by_alias=True,
                                                                                      exclude_none=True))


    @tracker.track_coverage_httpx(f"{APIRoutes.COURSES}/{{course_id}}")
    @allure.step('Удаление курса по id {course_id}')
    def delete_course_api(self, course_id: str) -> Response:
        """
        Метод удаления курса.

        :param course_id: Идентификатор курса.
        :return: Ответ от сервера в виде объекта httpx.Response
        """
        return self.delete(f"{APIRoutes.COURSES}/{course_id}")







def get_courses_client(user: AuthenticationUserSchema) -> CoursesClient:
    """
    Функция создаёт экземпляр CoursesClient с уже настроенным HTTP-клиентом.

    :return: Готовый к использованию CoursesClient.
    """
    return CoursesClient(client=get_private_http_client(user))
