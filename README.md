# 🚀 Search API Test Automation Framework

[cite_start]Этот репозиторий содержит фреймворк для автоматизированного тестирования Search API 
(Универсальный поиск филиалов на базе Elasticsearch с fallback на PostgreSQL). 

Проект построен на Python с использованием `pytest` и `requests`, 
реализует паттерн кастомного API-клиента и генерирует подробные HTML-отчеты через **Allure**.

## 🛠 Технологический стек
* **Python 3.10+** — основной язык программирования
* **Pytest** — мощный раннер для тестов
* **Requests** — HTTP-клиент для отправки запросов
* **Allure Report** — система построения красивых и понятных отчетов
* **Python-dotenv** — безопасная работа с переменными окружения

## 📂 Структура проекта
```text
search_api_tests/
├── api/                    # Слой API клиентов (BaseClient, SearchApiClient)
├── tests/                  # Автотесты
│   ├── test_search.py      # Базовый поиск, фильтрация, пагинация
│   ├── test_suggest.py     # Автодополнение поискового запроса
│   ├── test_correct_popular.py # Исправление опечаток и топ запросов
│   ├── test_history_and_tracking.py # JWT-авторизация, клики, история
│   └── test_security.py    # Базовые проверки на SQLi/XSS и IDOR
├── conftest.py             # Фикстуры pytest и инициализация клиента
├── requirements.txt        # Зависимости проекта
└── .env.example            # Пример файла с переменными окружения