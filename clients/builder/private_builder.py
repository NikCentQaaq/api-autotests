from httpx import Client
from pydantic import BaseModel

from clients.auth.auth_client import get_authentication_client, LoginRequestSchema
from clients.event_hooks import curl_event_hook, log_request_event_hook, log_response_event_hook
from config import settings


class AuthenticationUserSchema(BaseModel):  # Структура данных пользователя для авторизации
    email: str
    password: str




def get_private_http_client(user: AuthenticationUserSchema) -> Client:
    """
    Функция создаёт экземпляр httpx.Client с аутентификацией пользователя.

    :param user: Объект AuthenticationUserSchema с email и паролем пользователя.
    :return: Готовый к использованию объект httpx.Client с установленным заголовком Authorization.
    """

    # Инициализируем AuthenticationClient для аутентификации
    authentication_client = get_authentication_client()

    # Инициализируем запрос на аутентификацию
    login_request = LoginRequestSchema(email=user.email, password=user.password)
    # Выполняем POST запрос и аутентифицируемся
    login_response = authentication_client.login(login_request)


    return Client(
        timeout=settings.http_client.timeout,
        base_url=str(settings.http_client.url),
        headers={"Authorization": f"Bearer {login_response['token']['accessToken']}"},

        event_hooks={
            "request": [curl_event_hook, log_request_event_hook],  # Логируем исходящие HTTP-запросы + прикрепляем curl
            "response": [log_response_event_hook]  # Логируем полученные HTTP-ответы
        }
    )
