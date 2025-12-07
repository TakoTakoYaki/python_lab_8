# models/currency.py

class Currency:
    def __init__(self,
                 id: int | None,
                 num_code: str,
                 char_code: str,
                 name: str,
                 value: float,
                 nominal: int):
        self.__id = id
        self.num_code = num_code
        self.char_code = char_code
        self.__name = name
        self.value = value
        self.__nominal = nominal

    @property
    def id(self) -> int | None:
        return self.__id

    @id.setter
    def id(self, val: int | None):
        if val is None or (isinstance(val, int) and val > 0):
            self.__id = val
        else:
            raise ValueError("id должен быть положительным целым или None")

    @property
    def num_code(self) -> str:
        return self.__num_code

    @num_code.setter
    def num_code(self, val: str):
        if not isinstance(val, str) or not val.isdigit():
            raise ValueError("num_code должен быть строкой с цифрами")
        self.__num_code = val

    @property
    def char_code(self) -> str:
        return self.__char_code

    @char_code.setter
    def char_code(self, val: str):
        if not isinstance(val, str) or len(val) != 3:
            raise ValueError("Код валюты должен состоять из 3 символов")
        self.__char_code = val.upper()

    @property
    def name(self) -> str:
        return self.__name

    @property
    def value(self) -> float:
        return self.__value

    @value.setter
    def value(self, val: float):
        if not isinstance(val, (int, float)) or val < 0:
            raise ValueError("Курс валюты не может быть отрицательным")
        self.__value = float(val)

    @property
    def nominal(self) -> int:
        return self.__nominal
