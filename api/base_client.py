import requests
import logging

# Настраиваем базовое логирование, чтобы видеть в консоли, что именно мы отправляем
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


class BaseClient:
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.session = requests.Session()

    def _request(self, method: str, endpoint: str, **kwargs):
        """
        Внутренний метод для отправки запросов.
        Здесь мы логируем все входящие и исходящие данные.
        """
        url = f"{self.base_url}{endpoint}"

        logger.info(f"Отправляем {method} запрос на: {url}")
        if 'params' in kwargs and kwargs['params']:
            logger.info(f"Параметры запроса (Query): {kwargs['params']}")
        if 'json' in kwargs and kwargs['json']:
            logger.info(f"Тело запроса (Body): {kwargs['json']}")

        response = self.session.request(method, url, **kwargs)

        logger.info(f"Получен статус-код: {response.status_code}")
        # Логируем тело ответа, если оно есть (полезно для дебага падающих тестов)
        try:
            logger.debug(f"Тело ответа: {response.json()}")
        except ValueError:
            logger.debug(f"Тело ответа (не JSON): {response.text}")

        return response

    def get(self, endpoint: str, params=None, headers=None):
        return self._request("GET", endpoint, params=params, headers=headers)

    def post(self, endpoint: str, json=None, headers=None):
        return self._request("POST", endpoint, json=json, headers=headers)

    def delete(self, endpoint: str, headers=None):
        return self._request("DELETE", endpoint, headers=headers)