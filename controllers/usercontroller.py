from typing import List, Dict, Any
from controllers.databasecontroller import CurrencyRatesCRUD


class UserController:
    """
    Бизнес-логика для пользователей и подписок на валюты.
    """

    def __init__(self, db_controller: CurrencyRatesCRUD):
        self.db = db_controller

    def list_users(self) -> List[Dict[str, Any]]:
        return self.db.read_all_users()

    def get_user(self, user_id: int) -> Dict[str, Any] | None:
        return self.db.read_user_by_id(user_id)

    def list_user_currencies(self, user_id: int) -> List[Dict[str, Any]]:
        return self.db.read_user_currencies(user_id)

    def create_user(self, name: str) -> int:
        return self.db.create_user(name)

    def delete_user(self, user_id: int) -> None:
        self.db.delete_user(user_id)

    def add_subscription(self, user_id: int, currency_id: int) -> None:
        self.db.add_subscription(user_id, currency_id)

    def delete_subscription(self, user_id: int, currency_id: int) -> None:
        self.db.delete_subscription(user_id, currency_id)
