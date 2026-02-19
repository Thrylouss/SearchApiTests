import math
import pytest


class TestBasicSearch:
    """Проверка базового поиска (GET /api/search)"""

    @pytest.mark.parametrize("query, description", [
        ("KFC", "Точное название"),
        ("кофе", "Частичное совпадение"),
        ("choyxona", "Название на узбекском"),
        ("рестораны", "Категория"),
        ("капучино", "Товар"),
        ("скидка 50%", "Скидка"),
        ("Навои", "Адрес"),
        ("доставка", "Ключевые слова"),
        ("кафе", "Fuzzy поиск (опечатка)"),
    ])
    def test_search_valid_queries(self, api_client, query, description):
        response = api_client.search(params={"q": query})

        assert response.status_code == 200, f"Failed on: {description}"

        data = response.json().get("data")
        assert data is not None, "Missing 'data' in response"
        assert len(data) > 0, f"Empty results for query: '{query}'"

    def test_search_empty_result(self, api_client):
        """Проверка пустого ответа на несуществующий запрос"""
        response = api_client.search(params={"q": "несуществующий_запрос_12345"})
        assert response.status_code == 200

        resp_data = response.json()
        assert resp_data.get("data") == [], "Expected empty data array"

        meta = resp_data.get("meta", {})
        total = meta.get("total", resp_data.get("total"))
        assert total == 0, f"Expected total=0, got {total}"


class TestSearchValidation:
    """Проверка валидации параметров (ожидаем 422)"""

    @pytest.mark.parametrize("params, error_fragment", [
        ({}, "ошибка валидации"),
        ({"q": ""}, "минимум 1 символ"),
        ({"q": "a" * 256}, "не должен превышать 255"),
        ({"q": "test", "category_id": 999999}, "не существует"),
        ({"q": "test", "per_page": 100}, "max 50"),
        ({"q": "test", "page": 0}, "min 1"),
        ({"q": "test", "per_page": 0}, "min 1"),
    ])
    def test_search_validation_errors(self, api_client, params, error_fragment):
        response = api_client.search(params=params)

        assert response.status_code == 422, f"Expected 422, got {response.status_code} for params {params}"
        assert error_fragment.lower() in response.text.lower(), f"Error msg '{error_fragment}' not found in response"


class TestSearchPagination:
    """Пагинация (meta.current_page, per_page, last_page)"""

    def test_default_pagination(self, api_client):
        response = api_client.search(params={"q": "кофе"})
        assert response.status_code == 200

        meta = response.json().get("meta", {})
        assert meta.get("current_page") == 1
        assert meta.get("per_page") == 20

    def test_custom_pagination(self, api_client):
        response = api_client.search(params={"q": "кофе", "page": 2, "per_page": 5})
        assert response.status_code == 200

        resp_data = response.json()
        assert resp_data.get("meta", {}).get("current_page") == 2
        assert len(resp_data.get("data", [])) <= 5

    def test_out_of_bounds_page(self, api_client):
        response = api_client.search(params={"q": "кофе", "page": 9999})
        assert response.status_code == 200

        resp_data = response.json()
        assert resp_data.get("data") == []

        meta = resp_data.get("meta", {})
        assert "total" in meta
        assert isinstance(meta.get("total"), int)

    def test_last_page_calculation(self, api_client):
        per_page = 1
        response = api_client.search(params={"q": "кофе", "per_page": per_page})
        assert response.status_code == 200

        meta = response.json().get("meta", {})
        total = meta.get("total", 0)

        expected_last_page = math.ceil(total / per_page)
        assert meta.get("last_page") == expected_last_page


class TestSearchFilteringAndSorting:
    """Фильтрация, сортировка и дедупликация"""

    def test_category_filter(self, api_client):
        target_category = 1
        response = api_client.search(params={"q": "кофе", "category_id": target_category})
        assert response.status_code == 200

        data = response.json().get("data", [])
        assert len(data) > 0, "No data to test filtering"

        for item in data:
            assert item.get("category_id") == target_category, "Category filter failed"

    def test_geolocation_sorting(self, api_client):
        response = api_client.search(params={"q": "", "lat": 41.311, "long": 69.279})
        assert response.status_code == 200

        data = response.json().get("data", [])
        if len(data) > 1:
            distances = [item.get("distance", 0) for item in data]
            assert distances == sorted(distances), "Items are not sorted by distance"

    def test_relevance_sorting_without_geo(self, api_client):
        response = api_client.search(params={"q": "кофе"})
        assert response.status_code == 200

        data = response.json().get("data", [])
        assert len(data) > 0

        # TODO: Уточнить у бэкендеров, возвращают ли они 'score' или '_score'
        if len(data) > 1 and "score" in data[0]:
            scores = [item.get("score", 0) for item in data]
            assert scores == sorted(scores, reverse=True), "Relevance sorting failed"

    def test_deduplication_by_team_id(self, api_client):
        response = api_client.search(params={"q": "кофе"})
        assert response.status_code == 200

        data = response.json().get("data", [])
        team_ids = [item.get("team_id") for item in data if item.get("team_id") is not None]

        # Проверяем на дубликаты через множество
        assert len(team_ids) == len(set(team_ids)), "Found duplicated team_ids"
