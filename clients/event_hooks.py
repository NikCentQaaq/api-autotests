import allure
from h11 import Response
from httpx import Request

from tools.curl import make_curl_form_request
from tools.logger import get_logger

logger = get_logger('HTTP_CLIENT')


"""
Механизм HTTPX, позволяющий автоматически выполнять функции при отправке
HTTP-запроса и получении ответа

Используются для централизованного логирования запросов и ответов, 
чтобы не дублировать эту логику в каждом API-клиенте.
"""



def curl_event_hook(request: Request):
    """
      Event hook для автоматического прикрепления cURL команды к Allure отчету.

      :param request: HTTP-запрос, переданный в `httpx` клиент.
    """
    # Генерируем команду cURL из объекта запроса
    curl_command = make_curl_form_request(request)
    # Прикрепляем сгенерированную cURL команду к отчету Allure
    allure.attach(curl_command, 'cURL command', allure.attachment_type.TEXT)




def log_request_event_hook(request: Request):
    """
    Логирует информацию об отправленном HTTP-запросе.

    :param request: Объект запроса HTTPX.
    """
    logger.info(f'Запрос {request.method} {request.url}')


def log_response_event_hook(response: Response):
    """
    Логирует информацию о полученном HTTP-ответе.

    :param response: Объект ответа HTTPX.
    """
    logger.info(f'Получение ответа {response.status_code} {response.reason_phrase}  {response.url}')






