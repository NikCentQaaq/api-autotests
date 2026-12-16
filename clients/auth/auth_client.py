from typing import Any

import allure
from httpx import Response

from clients.api_coverage import tracker
from clients.auth.auth_schema import LoginRequestSchema, RefreshRequestSchema, LoginResponseSchema
from clients.builder.public_builder import get_public_http_client
from clients.api_client import APIClient
from tools.routes import APIRoutes


class AuthenticationClient(APIClient):
    """
    Клиент для работы с /api/v1/authentication
    """

    @tracker.track_coverage_httpx(f"{APIRoutes.AUTHENTICATION}/login")
    @allure.step('Авторизация пользователя')
    def login_api(self, request: LoginRequestSchema | dict[str, Any]) -> Response:
        """
        Метод выполняет аутентификацию пользователя.

        Принимает Pydantic-модель или словарь с данными запроса.

        :param request: Модель или словарь с данными пользователя.
        :return: Ответ от сервера в виде объекта httpx.Response.
        """

        # если request= модель, конвертируем в json
        if isinstance(request, LoginRequestSchema):
            request_data = request.model_dump(by_alias=True)

        else:
            request_data = request
            # Сразу передаем словарь

        return self.post(f"{APIRoutes.AUTHENTICATION}/login", json=request_data)




    @tracker.track_coverage_httpx(f"{APIRoutes.AUTHENTICATION}/refresh")
    @allure.step('Обновление токена аутентификации')
    def refresh_api(self, request: RefreshRequestSchema) -> Response:
        """
        Метод обновляет токен авторизации.

        :param request: Словарь с refreshToken.
        :return: Ответ от сервера в виде объекта httpx.Response
        """

        return self.post(f"{APIRoutes.AUTHENTICATION}/refresh", json=request.model_dump(by_alias=True))






    def login(self, request: LoginRequestSchema) -> LoginResponseSchema:
        response = self.login_api(request)  # Отправляем запрос на аутентификацию
        return response.json()  # Извлекаем JSON из ответа





# Получение APIClient полностью готового к работе
def get_authentication_client() -> AuthenticationClient:
    """
    Функция создаёт экземпляр AuthenticationClient с уже настроенным HTTP-клиентом.

    :return: Готовый к использованию AuthenticationClient.
    """
    return AuthenticationClient(client=get_public_http_client())
