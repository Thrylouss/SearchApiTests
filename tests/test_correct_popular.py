import pytest


class TestSearchCorrect:
    """Проверка исправления опечаток (GET /api/search/correct)"""

    def test_correct_typo(self, api_client):
        query = "кафе"
        response = api_client.correct(params={"q": query})
        assert response.status_code == 200

        data = response.json().get("data", response.json())

        assert data.get("corrected") == "кофе", f"Expected 'кофе', got {data.get('corrected')}"
        assert data.get("confidence", 0) > 0, "Confidence should be > 0"

        assert str(data.get("original", "")).lower() == query.lower(), "Original field mismatch"
        assert isinstance(data.get("confidence"), (int, float)), "Confidence must be numeric"

        source = data.get("source")
        assert isinstance(source, str) or source is None, "Source must be string or null"

    def test_correct_no_typo(self, api_client):
        response = api_client.correct(params={"q": "кофе"})
        assert response.status_code == 200

        data = response.json().get("data", response.json())
        corrected = data.get("corrected")
        original = data.get("original")

        assert corrected is None or corrected == original, f"Unexpected corrected value: {corrected}"

    @pytest.mark.parametrize("params, expected_status", [
        ({"q": "x"}, 422),  # Length < 2
        ({"q": "a" * 256}, 422)  # Length > 255
    ])
    def test_correct_validation_errors(self, api_client, params, expected_status):
        response = api_client.correct(params=params)
        assert response.status_code == expected_status, f"Validation failed for {params}"

    @pytest.mark.skip(reason="Requires SearchService downtime")
    def test_correct_service_unavailable(self, api_client):
        pass


class TestSearchPopular:
    """Проверка популярных запросов (GET /api/search/popular)"""

    def test_popular_default_behavior(self, api_client):
        response = api_client.popular()
        assert response.status_code == 200

        resp_data = response.json()

        assert resp_data.get("period") == "week", "Default period should be 'week'"
        assert resp_data.get("limit") == 5, "Default limit should be 5"

        popular_items = resp_data.get("popular", [])
        assert isinstance(popular_items, list)
        assert len(popular_items) <= 5

        if popular_items:
            counts = []
            for item in popular_items:
                assert "query" in item and isinstance(item["query"], str)
                assert "search_count" in item and isinstance(item["search_count"], int)
                counts.append(item["search_count"])

            assert counts == sorted(counts, reverse=True), "Items not sorted by search_count desc"

    def test_popular_custom_limit(self, api_client):
        limit = 10
        response = api_client.popular(params={"limit": limit})
        assert response.status_code == 200

        popular_items = response.json().get("popular", [])
        assert len(popular_items) <= limit, f"Expected <= {limit} items"

    @pytest.mark.parametrize("period", ["today", "week", "month"])
    def test_popular_valid_periods(self, api_client, period):
        response = api_client.popular(params={"period": period})
        assert response.status_code == 200
        assert response.json().get("period") == period

    @pytest.mark.parametrize("params, error_text", [
        ({"period": "year"}, "ошибка валидации"),
        ({"limit": 100}, "max 50")
    ])
    def test_popular_validation_errors(self, api_client, params, error_text):
        response = api_client.popular(params=params)
        assert response.status_code == 422
        assert error_text.lower() in response.text.lower(), f"Expected error '{error_text}' not found"