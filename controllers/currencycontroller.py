from typing import List, Dict, Any
from controllers.databasecontroller import CurrencyRatesCRUD


class CurrencyController:
    """
    Бизнес-логика для работы с валютами.
    CRUD делегируется в CurrencyRatesCRUD.
    """

    def __init__(self, db_controller: CurrencyRatesCRUD):
        self.db = db_controller

    def list_currencies(self) -> List[Dict[str, Any]]:
        return self.db.read_all_currencies()

    def update_currency(self, char_code: str, value: float) -> None:
        self.db.update_currency_value(char_code, value)

    def delete_currency(self, currency_id: int) -> None:
        self.db.delete_currency_by_id(currency_id)

    def get_by_char_code(self, char_code: str) -> List[Dict[str, Any]]:
        return self.db.read_currency_by_char_code(char_code)

    def create_currency(self, num_code: str, char_code: str,
                        name: str, value: float, nominal: int) -> None:
        data = [{
            "num_code": num_code,
            "char_code": char_code,
            "name": name,
            "value": value,
            "nominal": nominal,
        }]
        self.db.create_currencies(data)