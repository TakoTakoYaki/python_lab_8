from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

from jinja2 import Environment, PackageLoader, select_autoescape

from models import Author
from controllers.databasecontroller import CurrencyRatesCRUD
from controllers.currencycontroller import CurrencyController
from controllers.usercontroller import UserController
from controllers.pages import PagesController

APP_NAME = "CurrenciesListApp"

# Автор
main_author = Author("Николай Бадмаев", "P4150")

# Стартовые валюты
initial_currencies = [
    {"num_code": "840", "char_code": "USD", "name": "Доллар США", "value": 90.0, "nominal": 1},
    {"num_code": "978", "char_code": "EUR", "name": "Евро", "value": 91.0, "nominal": 1},
    {"num_code": "826", "char_code": "GBP", "name": "Фунт стерлингов", "value": 100.0, "nominal": 1},
]

# Стартовые пользователи
initial_users = [
    {"name": "Алиса"},
    {"name": "Боб"},
]

# Подписки: Алиса -> USD, EUR; Боб -> GBP
initial_user_currencies = [
    {"user_id": 1, "currency_id": 1},
    {"user_id": 1, "currency_id": 2},
    {"user_id": 2, "currency_id": 3},
]

# --- БД и контроллеры ---

db = CurrencyRatesCRUD(initial_currencies)
db.create_users(initial_users)
db.create_user_currencies(initial_user_currencies)

currency_controller = CurrencyController(db)
user_controller = UserController(db)

# --- Jinja2 + PagesController ---

env = Environment(
    loader=PackageLoader("myapp"),
    autoescape=select_autoescape()
)

pages = PagesController(env, APP_NAME, main_author)


class MyRequestHandler(BaseHTTPRequestHandler):
    def _send_html(self, html: str, status: int = 200):
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode("utf-8"))

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        print("REQUEST:", path, query)

        if path == "/":
            currencies = currency_controller.list_currencies()
            nav = [
                {"caption": "Главная", "href": "/"},
                {"caption": "Пользователи", "href": "/users"},
                {"caption": "Валюты", "href": "/currencies"},
                {"caption": "Об авторе", "href": "/author"},
            ]
            html = pages.render_index(nav, currencies)
            self._send_html(html)

        elif path == "/currencies":
            message = None

            # 1) Обновление курса существующей валюты
            if "char_code" in query and "value" in query:
                char_code = query["char_code"][0]
                try:
                    value = float(query["value"][0])
                    currency_controller.update_currency(char_code, value)
                    msg_upd = f"Курс {char_code.upper()} обновлён до {value}"
                    message = msg_upd
                except ValueError:
                    msg_err = "Ошибка: некорректное значение курса при обновлении"
                    message = msg_err

            # 2) Добавление новой валюты
            if ("add_num_code" in query and
                "add_char_code" in query and
                "add_name" in query and
                "add_value" in query and
                "add_nominal" in query):

                num_code = query["add_num_code"][0].strip()
                char_code_new = query["add_char_code"][0].strip()
                name = query["add_name"][0].strip()

                try:
                    value_new = float(query["add_value"][0])
                    nominal = int(query["add_nominal"][0])
                    currency_controller.create_currency(
                        num_code=num_code,
                        char_code=char_code_new,
                        name=name,
                        value=value_new,
                        nominal=nominal,
                    )
                    msg_add = f"Добавлена валюта {char_code_new.upper()} ({name}) с курсом {value_new}"
                    message = (message + " | " + msg_add) if message else msg_add
                except ValueError:
                    msg_err = "Ошибка: некорректные данные при добавлении валюты"
                    message = (message + " | " + msg_err) if message else msg_err

            currencies = currency_controller.list_currencies()
            html = pages.render_currencies(currencies, message)
            self._send_html(html)

        elif path == "/currency/delete":
            if "id" not in query:
                self._send_html("<h1>Missing id</h1>", status=400)
                return
            try:
                cid = int(query["id"][0])
            except ValueError:
                self._send_html("<h1>Invalid id</h1>", status=400)
                return
            currency_controller.delete_currency(cid)
            self.send_response(302)
            self.send_header("Location", "/currencies")
            self.end_headers()

        elif path == "/currency/update":
            # запасной маршрут: обновить и вернуться на /currencies
            if "char_code" in query and "value" in query:
                char_code = query["char_code"][0]
                try:
                    value = float(query["value"][0])
                except ValueError:
                    self._send_html("<h1>Invalid value</h1>", status=400)
                    return
                currency_controller.update_currency(char_code, value)
                self.send_response(302)
                self.send_header("Location", "/currencies")
                self.end_headers()
            else:
                self._send_html("<h1>Missing parameters</h1>", status=400)

        elif path == "/currency/show":
            db.debug_show_all_currencies()
            self._send_html("<h1>Смотри консоль сервера</h1>")

        elif path == "/users":
            users = user_controller.list_users()
            html = pages.render_users(users)
            self._send_html(html)

        elif path == "/user":
            if "id" not in query:
                self._send_html("<h1>Missing id</h1>", status=400)
                return
            try:
                user_id = int(query["id"][0])
            except ValueError:
                self._send_html("<h1>Invalid id</h1>", status=400)
                return

            user = user_controller.get_user(user_id)
            if user is None:
                self._send_html("<h1>User not found</h1>", status=404)
                return

            subscriptions = user_controller.list_user_currencies(user_id)
            all_currencies = currency_controller.list_currencies()
            html = pages.render_user(user, subscriptions, all_currencies)
            self._send_html(html)

        elif path == "/user/add":
            if "name" not in query:
                self._send_html("<h1>Missing name</h1>", status=400)
                return
            name = query["name"][0].strip()
            if not name:
                self._send_html("<h1>Empty name</h1>", status=400)
                return
            user_controller.create_user(name)
            self.send_response(302)
            self.send_header("Location", "/users")
            self.end_headers()

        elif path == "/user/delete":
            if "id" not in query:
                self._send_html("<h1>Missing id</h1>", status=400)
                return
            try:
                user_id = int(query["id"][0])
            except ValueError:
                self._send_html("<h1>Invalid id</h1>", status=400)
                return
            user_controller.delete_user(user_id)
            self.send_response(302)
            self.send_header("Location", "/users")
            self.end_headers()

        elif path == "/user/subscribe":
            if "user_id" not in query or "currency_id" not in query:
                self._send_html("<h1>Missing parameters</h1>", status=400)
                return
            try:
                user_id = int(query["user_id"][0])
                currency_id = int(query["currency_id"][0])
            except ValueError:
                self._send_html("<h1>Invalid parameters</h1>", status=400)
                return
            user_controller.add_subscription(user_id, currency_id)
            self.send_response(302)
            self.send_header("Location", f"/user?id={user_id}")
            self.end_headers()

        elif path == "/user/unsubscribe":
            if "user_id" not in query or "currency_id" not in query:
                self._send_html("<h1>Missing parameters</h1>", status=400)
                return
            try:
                user_id = int(query["user_id"][0])
                currency_id = int(query["currency_id"][0])
            except ValueError:
                self._send_html("<h1>Invalid parameters</h1>", status=400)
                return
            user_controller.delete_subscription(user_id, currency_id)
            self.send_response(302)
            self.send_header("Location", f"/user?id={user_id}")
            self.end_headers()

        elif path == "/author":
            html = f"""
            <html><body>
            <h1>Об авторе</h1>
            <p>Имя: {main_author.name}</p>
            <p>Группа: {main_author.group}</p>
            <p><a href="/">На главную</a></p>
            </body></html>
            """
            self._send_html(html)

        else:
            self._send_html("<h1>404 Not Found</h1>", status=404)


def run_server(host: str = "localhost", port: int = 8080):
    httpd = HTTPServer((host, port), MyRequestHandler)
    print(f"Server is running on http://{host}:{port}")
    httpd.serve_forever()


if __name__ == "__main__":
    run_server()
