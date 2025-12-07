# controllers/databasecontroller.py

import sqlite3
from typing import Iterable, Dict, Any, List


class CurrencyRatesCRUD:
    """
    CRUD для currency + вспомогательные методы для user и user_currency.
    Работает с SQLite в памяти (:memory:).
    """

    def __init__(self, initial_currencies: Iterable[Dict[str, Any]] | None = None):
        # создаём БД
        self.__con = sqlite3.connect(":memory:")
        self.__con.row_factory = sqlite3.Row
        # включаем поддержку внешних ключей
        self.__con.execute("PRAGMA foreign_keys = ON")
        self.__cursor = self.__con.cursor()
        self.__create_tables()

        if initial_currencies:
            self.create_currencies(initial_currencies)

    def __create_tables(self) -> None:
        # таблица пользователей
        self.__con.execute(
            """
            CREATE TABLE IF NOT EXISTS user (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL
            );
            """
        )
        # таблица валют
        self.__con.execute(
            """
            CREATE TABLE IF NOT EXISTS currency (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                num_code TEXT NOT NULL,
                char_code TEXT NOT NULL,
                name TEXT NOT NULL,
                value FLOAT,
                nominal INTEGER
            );
            """
        )
        # таблица подписок пользователь–валюта (многие-ко-многим)
        self.__con.execute(
            """
            CREATE TABLE IF NOT EXISTS user_currency (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                currency_id INTEGER NOT NULL,
                FOREIGN KEY(user_id) REFERENCES user(id),
                FOREIGN KEY(currency_id) REFERENCES currency(id)
            );
            """
        )
        self.__con.commit()

    # currency crud

    def create_currencies(self, data: Iterable[Dict[str, Any]]) -> None:
        """
        Массовое создание валют.
        data: [{"num_code": ..., "char_code": ..., "name": ..., "value": ..., "nominal": ...}, ...]
        """
        sql = """
            INSERT INTO currency(num_code, char_code, name, value, nominal)
            VALUES(:num_code, :char_code, :name, :value, :nominal)
        """
        self.__cursor.executemany(sql, list(data))
        self.__con.commit()

    def read_all_currencies(self) -> List[Dict[str, Any]]:
        sql = "SELECT * FROM currency ORDER BY id"
        cur = self.__cursor.execute(sql)
        return [dict(row) for row in cur.fetchall()]

    def read_currency_by_char_code(self, char_code: str) -> List[Dict[str, Any]]:
        sql = "SELECT * FROM currency WHERE char_code = ?"
        cur = self.__cursor.execute(sql, (char_code.upper(),))
        return [dict(row) for row in cur.fetchall()]

    def update_currency_value(self, char_code: str, value: float) -> None:
        sql = "UPDATE currency SET value = ? WHERE char_code = ?"
        self.__cursor.execute(sql, (value, char_code.upper()))
        self.__con.commit()

    def delete_currency_by_id(self, currency_id: int) -> None:
        sql = "DELETE FROM currency WHERE id = ?"
        self.__cursor.execute(sql, (currency_id,))
        self.__con.commit()

    # user crd

    def create_users(self, data: Iterable[Dict[str, Any]]) -> None:
        """
        Массовое создание пользователей.
        data: [{"name": "Алиса"}, {"name": "Боб"}, ...]
        """
        sql = "INSERT INTO user(name) VALUES(:name)"
        self.__cursor.executemany(sql, list(data))
        self.__con.commit()

    def create_user(self, name: str) -> int:
        """
        Одиночное создание пользователя, возвращает id.
        """
        sql = "INSERT INTO user(name) VALUES(?)"
        cur = self.__cursor.execute(sql, (name,))
        self.__con.commit()
        return cur.lastrowid

    def read_all_users(self) -> List[Dict[str, Any]]:
        sql = "SELECT * FROM user ORDER BY id"
        cur = self.__cursor.execute(sql)
        return [dict(row) for row in cur.fetchall()]

    def read_user_by_id(self, user_id: int) -> Dict[str, Any] | None:
        sql = "SELECT * FROM user WHERE id = ?"
        cur = self.__cursor.execute(sql, (user_id,))
        row = cur.fetchone()
        return dict(row) if row else None

    def delete_user(self, user_id: int) -> None:
        """
        Удаляет все подписки пользователя и самого пользователя.
        """
        self.__cursor.execute("DELETE FROM user_currency WHERE user_id = ?", (user_id,))
        self.__cursor.execute("DELETE FROM user WHERE id = ?", (user_id,))
        self.__con.commit()

    # ========= USER_CURRENCY: CREATE / READ / DELETE =========

    def create_user_currencies(self, data: Iterable[Dict[str, Any]]) -> None:
        """
        Массовое создание подписок.
        data: [{"user_id": 1, "currency_id": 1}, ...]
        """
        sql = "INSERT INTO user_currency(user_id, currency_id) VALUES(:user_id, :currency_id)"
        self.__cursor.executemany(sql, list(data))
        self.__con.commit()

    def add_subscription(self, user_id: int, currency_id: int) -> None:
        """
        Добавить подписку пользователя на валюту.
        """
        sql = "INSERT INTO user_currency(user_id, currency_id) VALUES(?, ?)"
        self.__cursor.execute(sql, (user_id, currency_id))
        self.__con.commit()

    def delete_subscription(self, user_id: int, currency_id: int) -> None:
        """
        Удалить подписку пользователя на валюту.
        """
        sql = "DELETE FROM user_currency WHERE user_id = ? AND currency_id = ?"
        self.__cursor.execute(sql, (user_id, currency_id))
        self.__con.commit()

    def read_user_currencies(self, user_id: int) -> List[Dict[str, Any]]:
        """
        Возвращает список валют, на которые подписан пользователь,
        через JOIN user_currency + currency.
        """
        sql = """
            SELECT c.*
            FROM currency c
            JOIN user_currency uc ON uc.currency_id = c.id
            WHERE uc.user_id = ?
            ORDER BY c.char_code
        """
        cur = self.__cursor.execute(sql, (user_id,))
        return [dict(row) for row in cur.fetchall()]

    # debug

    def debug_show_all_currencies(self) -> None:
        print(self.read_all_currencies())

    def __del__(self):
        try:
            self.__cursor.close()
            self.__con.close()
        except Exception:
            pass
