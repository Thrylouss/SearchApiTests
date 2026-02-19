from api.base_client import BaseClient

class SearchApiClient(BaseClient):
    def __init__(self, base_url: str):
        super().__init__(base_url)

    def search(self, params=None):
        """Универсальный поиск филиалов """
        return self.get("/api/search", params=params) #

    def suggest(self, params=None):
        """Автодополнение поискового запроса """
        return self.get("/api/search/suggest", params=params) # [cite: 29]

    def correct(self, params=None):
        """Исправление опечаток """
        return self.get("/api/search/correct", params=params) # [cite: 32]

    def popular(self, params=None):
        """Топ популярных запросов """
        return self.get("/api/search/popular", params=params) # [cite: 36]

    def track_click(self, payload=None, headers=None):
        """Трекинг клика по результату """
        return self.post("/api/search/track-click", json=payload, headers=headers) # [cite: 39]

    def get_history(self, headers=None):
        """История поиска пользователя """
        return self.get("/api/search/history", headers=headers) # [cite: 41, 42]

    def delete_history_item(self, item_id: int, headers=None):
        """Удалить запись из истории """
        return self.delete(f"/api/search/history/{item_id}", headers=headers) # [cite: 44]

    def clear_history(self, headers=None):
        """Очистить всю историю поиска """
        return self.delete("/api/search/history", headers=headers) # [cite: 46]