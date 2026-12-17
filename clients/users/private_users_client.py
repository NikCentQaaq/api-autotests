import allure

from clients.api_client import APIClient
from httpx import Response

from clients.api_coverage import tracker
from clients.builder.private_builder import get_private_http_client
from clients.builder.private_builder import AuthenticationUserSchema
from clients.users.users_schema import GetUserResponseSchema, UpdateUserRequestSchema
from tools.routes import APIRoutes


class PrivateUsersClient(APIClient):
    """
    Клиент для работы с /api/v1/users
    """

    @tracker.track_coverage_httpx(f"{APIRoutes.USERS}/me")
    @allure.step('Получение текущего пользователя')
    def get_user_me_api(self) -> Response:
        """
        Метод получения текущего пользователя.

        :return: Ответ от сервера в виде объекта httpx.Response
        """
        return self.get(f"{APIRoutes.USERS}/me")


    @allure.step('Получение пользователя по id {user_id}')
    @tracker.track_coverage_httpx(f'{APIRoutes.USERS}/{{user_id}}')
    def get_user_api(self, user_id: str) -> Response:
        """
        Метод получения пользователя по идентификатору.

        :param user_id: Идентификатор пользователя.
        :return: Ответ от сервера в виде объекта httpx.Response
        """
        return self.get(f"{APIRoutes.USERS}/{user_id}")



    def get_user(self, user_id: str) -> GetUserResponseSchema:
        response = self.get_user_api(user_id)
        return response.json()



    @tracker.track_coverage_httpx(f'{APIRoutes.USERS}/{{user_id}}')
    @allure.step('Обновление пользователя по id {user_id}')
    def update_user_api(self, user_id: str, request: UpdateUserRequestSchema | dict) -> Response:
        """
        Метод обновления пользователя по идентификатору.

        :param user_id: Идентификатор пользователя.
        :param request: Словарь с email, lastName, firstName, middleName.
        :return: Ответ от сервера в виде объекта httpx.Response
        """
        # если request= модель, конвертируем в json
        if isinstance(request, UpdateUserRequestSchema):
            request_data = request.model_dump(by_alias=True, exclude_none=True)

        else:
            request_data = request
            # Сразу передаем словарь


        return self.patch(f"{APIRoutes.USERS}/{user_id}", json=request_data)

    @tracker.track_coverage_httpx(f'{APIRoutes.USERS}/{{user_id}}')
    @allure.step('Удаление пользователя по id {user_id}')
    def delete_user_api(self, user_id: str) -> Response:
        """
        Метод удаления пользователя по идентификатору.

        :param user_id: Идентификатор пользователя.
        :return: Ответ от сервера в виде объекта httpx.Response
        """
        return self.delete(f"/api/v1/users/{user_id}")





def get_private_users_client(user: AuthenticationUserSchema) -> PrivateUsersClient:
    """
    Функция создаёт экземпляр PrivateUsersClient с уже настроенным HTTP-клиентом.

    :return: Готовый к использованию PrivateUsersClient.
    """
    return PrivateUsersClient(client=get_private_http_client(user))
