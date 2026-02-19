import pytest


class TestSearchSuggest:
    """Проверка автодополнения (GET /api/search/suggest)"""

    def test_suggest_valid_structure_and_default_limit(self, api_client):
        response = api_client.suggest(params={"q": "ko"})
        assert response.status_code == 200

        resp_data = response.json()
        # Fallback на случай, если структура ответа изменится
        suggestions = resp_data.get("suggestions", resp_data.get("data", []))

        # Дефолтный лимит
        assert len(suggestions) <= 5, f"Expected <= 5 items, got {len(suggestions)}"

        for item in suggestions:
            assert "text" in item, "Missing 'text' field"
            assert "type" in item, "Missing 'type' field"

            # Проверяем на пустые строки
            assert bool(item["text"]), "Field 'text' is empty"
            assert bool(item["type"]), "Field 'type' is empty"

    def test_suggest_custom_limit(self, api_client):
        limit = 3
        response = api_client.suggest(params={"q": "ko", "limit": limit})
        assert response.status_code == 200

        resp_data = response.json()
        suggestions = resp_data.get("suggestions", resp_data.get("data", []))

        assert len(suggestions) <= limit, f"Expected <= {limit} items, got {len(suggestions)}"

    @pytest.mark.parametrize("params, expected_status", [
        ({"q": "ko", "limit": 15}, 422),  # Limit > 10
        ({"q": "K"}, 422),  # Length < 2
    ])
    def test_suggest_validation_errors(self, api_client, params, expected_status):
        response = api_client.suggest(params=params)
        assert response.status_code == expected_status, f"Failed validation for params: {params}"

    @pytest.mark.skip(reason="Requires SearchService downtime (need infrastructure setup)")
    def test_suggest_service_unavailable(self, api_client):
        # Ожидаем 503 "Search service not available"
        pass