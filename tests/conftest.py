import os
import pytest
from dotenv import load_dotenv
from api.search_client import SearchApiClient

# Загружаем переменные из файла .env в переменные окружения OS
load_dotenv()


@pytest.fixture(scope="session")
def base_url():
    """Фикстура для получения базового URL из .env"""
    url = os.getenv("BASE_URL")
    if not url:
        raise ValueError("BASE_URL не задан в файле .env")
    return url


@pytest.fixture(scope="session")
def api_client(base_url):
    """
    Фикстура, которая создает и отдает готовый клиент API.
    scope="session" означает, что клиент создастся один раз для всего прогона тестов.
    """
    client = SearchApiClient(base_url=base_url)
    return client


@pytest.fixture
def auth_headers():
    """
    Фикстура для эндпоинтов, требующих JWT авторизации.
    Возвращает словарь с заголовком Authorization.
    """
    token = os.getenv("TEST_JWT_TOKEN")
    if not token:
        pytest.skip("TEST_JWT_TOKEN не задан, пропускаем тест с авторизацией")

    return {"Authorization": f"Bearer {token}"}