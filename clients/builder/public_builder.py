from httpx import Client

from config import settings

"""
Builder собирает и настраивает объект httpx.Client, после чего передаёт его в APIClient. 
Специализированные API-клиенты наследуются от APIClient и используют 
уже настроенный HTTP-клиент для выполнения запросов к своим эндпоинтам.

В одном месте определяются общие настройки подключения к API:
- base_url — базовый адрес API;
- timeout — время ожидания ответа от сервера.

Готовый httpx.Client передаётся в конструкторы специализированных API-клиентов,
унаследованных от APIClient (например, AuthenticationClient и PublicUsersClient).

Вынесение создания HTTP-клиента в отдельную функцию позволяет:
- избежать дублирования настроек в разных API-клиентах;
- централизованно изменять параметры подключения;
- упростить создание и использование API-клиентов в тестах.
"""




def get_public_http_client() -> Client:
    """
    Функция создаёт экземпляр httpx.Client с базовыми настройками.

    :return: Готовый к использованию объект httpx.Client.
    """
    return Client(
        timeout=settings.http_client.timeout,
        base_url=str(settings.http_client.url)
    )