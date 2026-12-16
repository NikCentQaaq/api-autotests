from typing import Any

import allure

from clients.api_client import APIClient
from httpx import Response

from clients.api_coverage import tracker
from clients.builder.public_builder import get_public_http_client
from clients.users.users_schema import CreateUserRequestSchema, CreateUserResponseSchema
from tools.routes import APIRoutes


class PublicUsersClient(APIClient):
    """
    Клиент для работы с /api/v1/users
    """

    @tracker.track_coverage_httpx(APIRoutes.USERS)
    @allure.step('Создание пользователя')
    def create_user_api(self, request: CreateUserRequestSchema | dict[str, Any]) -> Response:
        """
        Метод создает пользователя.
        Принимает Pydantic-модель или словарь с данными запроса.

        :param request: Модель или словарь с данными пользователя.
        :return: Ответ от сервера в виде объекта httpx.Response.
        """
        # если request= модель, конвертируем в json
        if isinstance(request, CreateUserRequestSchema):
            request_data = request.model_dump(by_alias=True)

        else:
            request_data = request
            # Сразу передаем словарь


        return self.post(APIRoutes.USERS, json=request_data)



    def create_user(self, request: CreateUserRequestSchema) -> CreateUserResponseSchema:
        response = self.create_user_api(request)
        return response.json()







def get_public_users_client() -> PublicUsersClient:
    """
    Функция создаёт экземпляр PublicUsersClient с уже настроенным HTTP-клиентом.

    :return: Готовый к использованию PublicUsersClient.
    """
    return PublicUsersClient(client=get_public_http_client())

