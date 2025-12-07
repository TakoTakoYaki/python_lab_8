# Отчёт по лабораторной работе №9  
**Тема:** CRUD, SQLite, HTTPServer, Jinja2, MVC  

---

## 1. Цель работы

Целью работы было:

- реализовать CRUD-операции для сущностей бизнес-логики приложения (валюты, пользователи, подписки);
- научиться работать с базой данных SQLite в памяти (`:memory:`) через модуль `sqlite3`;
- понять роль первичных и внешних ключей в связях между таблицами (`user`, `currency`, `user_currency`);
- выделить контроллеры работы с БД и контроллеры страниц в отдельные модули;
- использовать архитектуру MVC (Models–Views–Controllers) и разделение ответственности;
- получать и отображать пользователям список валют и подписок;
- реализовать роутер на базе `HTTPServer`/`BaseHTTPRequestHandler`;
- протестировать контроллеры с помощью `unittest.mock`.

---

## 2. Модели, их свойства и связи

В проекте используются следующие модели (классы предметной области):

### 2.1. `Author`

- `name: str` - имя автора;
- `group: str` - учебная группа.

Геттеры и сеттеры проверяют тип значения и длину строки.  
Модель используется на главной странице и в разделе `/author`.

### 2.2. `Currency`

- `id: int` - идентификатор валюты (в БД - `INTEGER PRIMARY KEY AUTOINCREMENT`);
- `num_code: str` - цифровой код валюты (например, `"840"`);
- `char_code: str` - символьный код (например, `"USD"`);
- `name: str` - название (`"Доллар США"`);
- `value: float` - текущий курс;
- `nominal: int` - номинал (за сколько единиц указан курс).

Сеттеры проверяют корректность символьного кода (`len == 3`), неотрицательность курса и т.п.

### 2.3. `User`

- `id: int` - идентификатор пользователя;
- `name: str` - имя пользователя.

Используется для отображения списков пользователей и просмотра их подписок.

### 2.4. `UserCurrency`

- `id: int` - идентификатор записи;
- `user_id: int` - внешний ключ на `user.id`;
- `currency_id: int` - внешний ключ на `currency.id`.

Реализует связь «многие ко многим» между пользователями и валютами (подписки).

### 2.5. Связи в БД

```sql
CREATE TABLE user (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL
);

CREATE TABLE currency (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    num_code TEXT NOT NULL,
    char_code TEXT NOT NULL,
    name TEXT NOT NULL,
    value FLOAT,
    nominal INTEGER
);

CREATE TABLE user_currency (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    currency_id INTEGER NOT NULL,
    FOREIGN KEY(user_id) REFERENCES user(id),
    FOREIGN KEY(currency_id) REFERENCES currency(id)
);
```
- `PRIMARY KEY` гарантирует уникальность строки и удобную адресацию;

- `FOREIGN KEY` обеспечивает целостность связей: `user_currency` не может ссылаться на несуществующего `user` или `currency`.
## 3. Структура проекта
```text
myapp/
├── myapp.py                   # главный файл: HTTPServer, маршруты, инициализация
├── models/
│   ├── __init__.py            # экспорт моделей
│   ├── app.py                 # класс App
│   ├── author.py              # класс Author
│   ├── currency.py            # класс Currency
│   ├── user.py                # класс User
│   └── user_currency.py       # класс UserCurrency
├── controllers/
│   ├── __init__.py            # пометка пакета controllers
│   ├── databasecontroller.py  # класс CurrencyRatesCRUD: работа с SQLite (:memory:)
│   ├── currencycontroller.py  # CurrencyController: бизнес-логика валют
│   ├── usercontroller.py      # UserController: пользователи и подписки
│   └── pages.py               # PagesController: рендеринг шаблонов через Jinja2
├── templates/
│   ├── index.html             # главная страница
│   ├── currencies.html        # список валют + обновление + добавление + удаление
│   ├── users.html             # список пользователей + добавление + удаление
│   └── user.html              # страница одного пользователя и его подписок
├── utils/
│   └── currencies_api.py      # функция get_currencies
└── tests/
    ├── test_currency_controller.py  # тесты CurrencyController с unittest.mock
    └── test_user_controller.py      # тесты UserController с unittest.mock
```
**Роли**:

- **Models** — только данные + проверки (никакой БД, HTTP или шаблонов).

- **Controllers**:

  - `databasecontroller.py` — чистая работа с SQLite;

  - `currencycontroller.py`, `usercontroller.py` — бизнес-логика;

  - `pages.py` — рендеринг HTML.

- **Views** — HTML-шаблоны Jinja2.

- **myapp.py** — точка входа: HTTPServer, роутер, создание контроллеров, маршрутизация.

## 4. Реализация CRUD с примерами SQL-запросов
### 4.1. CurrencyRatesCRUD (SQLite in-memory)

Подключение:
```python
self.__con = sqlite3.connect(":memory:")
self.__con.row_factory = sqlite3.Row
self.__con.execute("PRAGMA foreign_keys = ON")
self.__cursor = self.__con.cursor()
```

**CREATE** (currency)
```python
def create_currencies(self, data: Iterable[Dict[str, Any]]) -> None:
    sql = """
        INSERT INTO currency(num_code, char_code, name, value, nominal)
        VALUES(:num_code, :char_code, :name, :value, :nominal)
    """
    self.__cursor.executemany(sql, list(data))
    self.__con.commit()
```

**READ** (currency)
```python
def read_all_currencies(self) -> List[Dict[str, Any]]:
    sql = "SELECT * FROM currency ORDER BY id"
    cur = self.__cursor.execute(sql)
    return [dict(row) for row in cur.fetchall()]

def read_currency_by_char_code(self, char_code: str) -> List[Dict[str, Any]]:
    sql = "SELECT * FROM currency WHERE char_code = ?"
    cur = self.__cursor.execute(sql, (char_code.upper(),))
    return [dict(row) for row in cur.fetchall()]
```

**UPDATE** (currency)
```python
def update_currency_value(self, char_code: str, value: float) -> None:
    sql = "UPDATE currency SET value = ? WHERE char_code = ?"
    self.__cursor.execute(sql, (value, char_code.upper()))
    self.__con.commit()
```

**DELETE** (currency)
```python
def delete_currency_by_id(self, currency_id: int) -> None:
    sql = "DELETE FROM currency WHERE id = ?"
    self.__cursor.execute(sql, (currency_id,))
    self.__con.commit()
```

### 4.2. CRUD для пользователей и подписок

Создание пользователей:
```python
def create_users(self, data: Iterable[Dict[str, Any]]) -> None:
    sql = "INSERT INTO user(name) VALUES(:name)"
    self.__cursor.executemany(sql, list(data))
    self.__con.commit()
```

Чтение пользователей:
```python
def read_all_users(self) -> List[Dict[str, Any]]:
    sql = "SELECT * FROM user ORDER BY id"
    cur = self.__cursor.execute(sql)
    return [dict(row) for row in cur.fetchall()]
```


Удаление пользователя (с удалением подписок):
```python
def delete_user(self, user_id: int) -> None:
    self.__cursor.execute("DELETE FROM user_currency WHERE user_id = ?", (user_id,))
    self.__cursor.execute("DELETE FROM user WHERE id = ?", (user_id,))
    self.__con.commit()
```

Подписки (user_currency):
```python
def add_subscription(self, user_id: int, currency_id: int) -> None:
    sql = "INSERT INTO user_currency(user_id, currency_id) VALUES(?, ?)"
    self.__cursor.execute(sql, (user_id, currency_id))
    self.__con.commit()

def delete_subscription(self, user_id: int, currency_id: int) -> None:
    sql = "DELETE FROM user_currency WHERE user_id = ? AND currency_id = ?"
    self.__cursor.execute(sql, (user_id, currency_id))
    self.__con.commit()
```

## 5. Скриншоты работы приложения
### 5.1. Главная страница `/` — имя приложения, автор, группа, список валют.
![main.PNG](img%2Fmain.PNG)

### 5.2. Страница `/currencies` — таблица валют + форма обновления курса и форма добавления новой
![currencies.PNG](img%2Fcurrencies.PNG)

Добавление:
![curr_add.PNG](img%2Fcurr_add.PNG)

Обновление:
![curr_upd.PNG](img%2Fcurr_upd.PNG)

### 5.3. Страница `/users` — список пользователей + форма добавления нового пользователя.
![users.PNG](img%2Fusers.PNG)

### 5.4 Страница `/user?id=...` — информация о конкретном пользователе, его подписки и список всех валют с кнопками «Подписаться/Отписаться».
![user_id.PNG](img%2Fuser_id.PNG)

## 6. Примеры тестов с unittest.mock и результаты
### 6.1. Тесты `CurrencyController` (с мок-объектом БД)

```python
import unittest
from unittest.mock import MagicMock
from controllers.currencycontroller import CurrencyController


class TestCurrencyController(unittest.TestCase):

    def setUp(self):
        self.mock_db = MagicMock()
        self.controller = CurrencyController(self.mock_db)

    def test_list_currencies_calls_db_and_returns_data(self):
        self.mock_db.read_all_currencies.return_value = [
            {"id": 1, "char_code": "USD", "value": 90.0},
            {"id": 2, "char_code": "EUR", "value": 91.0},
        ]

        result = self.controller.list_currencies()

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["char_code"], "USD")
        self.mock_db.read_all_currencies.assert_called_once()

    def test_update_currency_delegates_to_db(self):
        self.controller.update_currency("usd", 100.5)
        self.mock_db.update_currency_value.assert_called_once_with("usd", 100.5)

    def test_create_currency_uses_create_currencies(self):
        self.controller.create_currency(
            num_code="036",
            char_code="AUD",
            name="Австралийский доллар",
            value=52.85,
            nominal=1,
        )
        self.mock_db.create_currencies.assert_called_once()
```

### 6.2. Тесты `UserController` (с мок-объектом БД)
```python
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

    def test_add_subscription_calls_db(self):
        self.controller.add_subscription(user_id=1, currency_id=2)
        self.mock_db.add_subscription.assert_called_once_with(1, 2)
```
### 6.3. Вывод тестов
![test.PNG](img%2Ftest.PNG)

### 7. Выводы

В ходе работы я:

- реализовал полноценный CRUD для сущностей currency, user и user_currency на базе SQLite в памяти (:memory:);

- на практике увидел, как первичные ключи обеспечивают уникальность записей, а внешние ключи — целостность связей между пользователями и их подписками на валюты;

- разделил код согласно архитектуре MVC:

  - модели хранят только данные и валидацию;

  - контроллеры отвечают либо за доступ к БД (databasecontroller), либо за бизнес-логику (currencycontroller, usercontroller), либо за рендеринг (pages);

  - представления реализованы через шаблоны Jinja2;

- научился работать с HTTPServer / BaseHTTPRequestHandler: реализовал простой роутер на чистом Python без фреймворков, обработал маршруты /, /users, /user, /currencies, /author и вспомогательные для CRUD;

- настроил обновление и добавление валют прямо с веб-страницы /currencies без перехода на отдельные «страницы успеха»;

- использовал unittest и unittest.mock для тестирования контроллеров, отделив логику от конкретной реализации БД.

В итоге получилось небольшое веб-приложение, демонстрирующее:

- работу с HTTP и маршрутизацией,

- шаблонизацию Jinja2,

- CRUD-операции в SQLite,

- и применение архитектуры MVC в учебном проекте.