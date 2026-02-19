import pytest


class TestSearchSecurity:
    """Проверки безопасности (SQLi, XSS, Auth, IDOR)"""

    @pytest.mark.parametrize("payload", [
        " OR 1=1",
        "<script>alert(1)</script>",
        "%",
        "'; DROP TABLE branches; --"
    ])
    def test_search_injections(self, api_client, payload):
        response = api_client.search(params={"q": payload})

        # Если бэкенд падает в 500, значит SQL-инъекция сломала синтаксис базы — это критический баг
        assert response.status_code != 500, f"Critical: 500 error on payload {payload}"

        # Ожидаем, что сервер безопасно переварит запрос (вернет пустой список или ошибку валидации)
        assert response.status_code in [200, 422], f"Expected safe status (200/422), got {response.status_code}"

    def test_access_history_without_jwt(self, api_client):
        response = api_client.get_history()
        assert response.status_code == 401, "Security flaw: History is accessible without auth token"

    def test_idor_delete_others_history(self, api_client, auth_headers):
        # TODO: В полноценном CI тут нужно запрашивать токен User B и пытаться удалить его запись
        # токеном User A. В рамках текущего скоупа проверяем на рандомном большом ID.
        fake_id = 999999999

        response = api_client.delete_history_item(fake_id, headers=auth_headers)

        assert response.status_code == 404, f"Potential IDOR! Expected 404, got {response.status_code}"
        assert "не найдена" in response.text.lower()