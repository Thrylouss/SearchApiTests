import pytest


class TestTrackClick:
    """Трекинг кликов (POST /api/search/track-click)"""

    @pytest.mark.parametrize("result_type", ["branch", "product", "discount"])
    def test_track_click_valid_types(self, api_client, result_type):
        payload = {
            "query": "кофе",
            "result_id": 1,
            "result_type": result_type
        }
        response = api_client.track_click(payload=payload)

        assert response.status_code == 200, f"Failed for type: {result_type}"
        assert response.json().get("success") is True

    @pytest.mark.parametrize("payload, expected_status", [
        ({"query": "кофе", "result_id": 1, "result_type": "unknown"}, 422),
        ({}, 422)
    ])
    def test_track_click_validation_errors(self, api_client, payload, expected_status):
        response = api_client.track_click(payload=payload)
        assert response.status_code == expected_status

    def test_track_click_with_auth(self, api_client, auth_headers):
        payload = {"query": "тест", "result_id": 2, "result_type": "branch"}
        response = api_client.track_click(payload=payload, headers=auth_headers)

        assert response.status_code == 200
        assert response.json().get("success") is True


class TestSearchHistory:
    """История поиска (JWT авторизация)"""

    def test_get_history_unauthorized(self, api_client):
        response = api_client.get_history()
        assert response.status_code == 401

    def test_get_history_authorized(self, api_client, auth_headers):
        # Делаем поисковый запрос, чтобы история 100% не была пустой
        api_client.search(params={"q": "автотест"}, headers=auth_headers)

        response = api_client.get_history(headers=auth_headers)
        assert response.status_code == 200

        history = response.json().get("history", response.json())
        assert isinstance(history, list)
        assert len(history) <= 5

        if history:
            first_item = history[0]
            # Быстрая проверка наличия всех нужных ключей в словаре
            assert all(k in first_item for k in
                       ("id", "query", "results_count", "searched_at")), "Missing keys in history item"

    def test_delete_history_item(self, api_client, auth_headers):
        history_response = api_client.get_history(headers=auth_headers)
        history = history_response.json().get("history", history_response.json())

        if not history:
            pytest.skip("Empty history, skipping delete test")

        item_id = history[0]["id"]

        # Удаляем существующую запись
        delete_resp = api_client.delete_history_item(item_id, headers=auth_headers)
        assert delete_resp.status_code == 200
        assert "удалена" in delete_resp.text.lower()

        # Пытаемся удалить повторно (ожидаем 404)
        delete_again_resp = api_client.delete_history_item(item_id, headers=auth_headers)
        assert delete_again_resp.status_code == 404

    def test_clear_all_history(self, api_client, auth_headers):
        clear_resp = api_client.clear_history(headers=auth_headers)
        assert clear_resp.status_code == 200
        assert "очищена" in clear_resp.text.lower()

        history_response = api_client.get_history(headers=auth_headers)
        history = history_response.json().get("history", history_response.json())
        assert history == [], "History should be empty after clear"


class TestSearchSecurity:
    """Проверки безопасности (SQLi, XSS, IDOR)"""

    @pytest.mark.parametrize("payload", [
        " OR 1=1",
        "<script>alert(1)</script>",
        "%",
        "'; DROP TABLE branches; --"
    ])
    def test_search_injections(self, api_client, payload):
        response = api_client.search(params={"q": payload})
        # Главное - сервер не должен падать с 500 ошибкой при инъекциях
        assert response.status_code in [200,
                                        422], f"Vulnerability detected! Status: {response.status_code} for payload: {payload}"

    def test_idor_delete_others_history(self, api_client, auth_headers):
        # Подставляем заведомо чужой/несуществующий ID
        fake_id = 999999999
        response = api_client.delete_history_item(fake_id, headers=auth_headers)

        assert response.status_code == 404, "IDOR vulnerability: expected 404 when deleting other user's history"