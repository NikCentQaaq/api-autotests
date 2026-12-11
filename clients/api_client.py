from typing import Any

import allure
from httpx import Response
from httpx import Client, URL, QueryParams
from httpx._types import RequestFiles, RequestData

"""
Базовый API клиент, принимающий объект httpx.Client через конструктор (Не создаёт его самостоятельно!


= можно передать внутрь настроенный httpx.Client (с заголовками и тд)
независимо от этих настроек APIClient будет предоставлять одни и те же методы
 
 
Такое разделение ответственности позволяет:
- централизованно реализовать общую логику HTTP-запросов;
- повторно использовать один APIClient в специализированных клиентах 
(переиспользовать общую реализацию и передавать клиентам разные настройки, не дублируя код);
- передавать HTTP-клиенты с разными настройками (например, public/private);
- независимо настраивать базовый URL, таймауты, заголовки и авторизацию
  на уровне создания httpx.Client.

Специализированные API-клиенты наследуются от APIClient и добавляют
методы для работы с конкретными эндпоинтами API.
"""





class APIClient:
    def __init__(self, client: Client):
        self.client = client



    @allure.step('Отправка запроса GET {url}')
    def get(self, url: URL | str, params: QueryParams | None = None) -> Response:
        return self.client.get(url, params=params)

    @allure.step('Отправка запроса POST {url}')
    def post(
            self,
            url: URL | str,
            json: Any | None = None,
            data: RequestData | None = None,
            files: RequestFiles | None = None
    ) -> Response:
        return self.client.post(url, json=json, data=data, files=files)

    @allure.step('Отправка запроса PATCH {url}')
    def patch(self, url: URL | str, json: Any | None = None) -> Response:
        return self.client.patch(url, json=json)


    @allure.step('Отправка запроса DELETE {url}')
    def delete(self, url: URL | str) -> Response:
        return self.client.delete(url)



