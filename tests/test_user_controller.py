import unittest
from unittest.mock import MagicMock

from controllers.usercontroller import UserController


class TestUserController(unittest.TestCase):

    def setUp(self):
        self.mock_db = MagicMock()
        self.controller = UserController(self.mock_db)

    def test_list_users_calls_db_and_returns_result(self):
        self.mock_db.read_all_users.return_value = [
            {"id": 1, "name": "Алиса"},
            {"id": 2, "name": "Боб"},
        ]

        result = self.controller.list_users()

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["name"], "Алиса")
        self.mock_db.read_all_users.assert_called_once()

    def test_get_user_calls_db_with_correct_id(self):
        self.mock_db.read_user_by_id.return_value = {"id": 1, "name": "Алиса"}

        result = self.controller.get_user(1)

        self.assertEqual(result["name"], "Алиса")
        self.mock_db.read_user_by_id.assert_called_once_with(1)

    def test_list_user_currencies_uses_db(self):
        self.mock_db.read_user_currencies.return_value = [
            {"char_code": "USD", "value": 90.0},
            {"char_code": "EUR", "value": 91.0},
        ]

        result = self.controller.list_user_currencies(1)

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["char_code"], "USD")
        self.mock_db.read_user_currencies.assert_called_once_with(1)

    def test_create_user_calls_db_and_returns_id(self):
        self.mock_db.create_user.return_value = 10

        new_id = self.controller.create_user("Человек")

        self.assertEqual(new_id, 10)
        self.mock_db.create_user.assert_called_once_with("Человек")

    def test_delete_user_calls_db(self):
        self.controller.delete_user(3)

        self.mock_db.delete_user.assert_called_once_with(3)

    def test_add_subscription_calls_db(self):
        self.controller.add_subscription(user_id=1, currency_id=2)

        self.mock_db.add_subscription.assert_called_once_with(1, 2)

    def test_delete_subscription_calls_db(self):
        self.controller.delete_subscription(user_id=1, currency_id=2)

        self.mock_db.delete_subscription.assert_called_once_with(1, 2)


if __name__ == "__main__":
    unittest.main()
