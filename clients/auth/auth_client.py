from httpx import Response
from clients.auth.auth_schema import LoginRequestSchema, RefreshRequestSchema, LoginResponseSchema
from clients.builder.public_builder import get_public_http_client
from clients.api_client import APIClient



class AuthenticationClient(APIClient):
    """
    Клиент для работы с /api/v1/authentication
    """


    def login_api(self, request: LoginRequestSchema) -> Response:
        """
        Метод выполняет аутентификацию пользователя.

        :param request: Словарь с email и password.
        :return: Ответ от сервера в виде объекта httpx.Response
        """

        return self.post("/api/v1/authentication/login", json=request.model_dump(by_alias=True))



    def refresh_api(self, request: RefreshRequestSchema) -> Response:
        """
        Метод обновляет токен авторизации.

        :param request: Словарь с refreshToken.
        :return: Ответ от сервера в виде объекта httpx.Response
        """

        return self.post("/api/v1/authentication/refresh", json=request.model_dump(by_alias=True))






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
