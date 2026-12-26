"""ЛР №6, вариант 15. Предметы, игрок и помещения станции."""

import math


class Item:
    NAMES = ("fuel", "balloon")

    def __init__(self, name):
        if name not in self.NAMES:
            raise ValueError("Неизвестный предмет.")
        self._name = name

    @property
    def name(self):
        return self._name

    def can_use(self, module):
        return self.name == "balloon" or (self.name == "fuel" and module == "diesel")

    def __str__(self):
        return self.name

    def __eq__(self, other):
        if not isinstance(other, Item):
            return NotImplemented
        return self.name == other.name


class Player:
    def __init__(self, module="living"):
        self._module = module
        self._inventory = []

    @property
    def module(self):
        return self._module

    def move_to(self, module):
        self._module = module

    @property
    def inventory(self):
        # Кортеж нельзя изменить через append или clear.
        return tuple(self._inventory)

    def has_item(self, name):
        return any(item.name == name for item in self._inventory)

    def add_item(self, item):
        if not isinstance(item, Item):
            raise TypeError("В инвентарь можно добавить только Item.")
        if item in self._inventory:
            return False
        self._inventory.append(item)
        return True

    def remove_item(self, name):
        for item in self._inventory:
            if item.name == name:
                self._inventory.remove(item)
                return True
        return False

    def usable_items(self):
        return [item.name for item in self._inventory if item.can_use(self.module)]

    def __str__(self):
        items = ", ".join(item.name for item in self._inventory) or "пусто"
        return f"Инвентарь: {items}"


class Module:
    MIN_TEMP = -30
    WARN_TEMP = -20

    def __init__(self, name, temperature):
        self._name = name
        self._temperature = self._limit_temperature(temperature)

    @property
    def name(self):
        return self._name

    @property
    def temperature(self):
        return self._temperature

    @classmethod
    def _limit_temperature(cls, value):
        if type(value) is not int and (type(value) is not float or not math.isfinite(value)):
            raise ValueError("Температура должна быть конечным числом.")
        return max(cls.MIN_TEMP, value)

    def change_temperature(self, delta):
        if type(delta) not in (int, float):
            raise ValueError("Изменение температуры должно быть числом.")
        self._temperature = self._limit_temperature(self.temperature + delta)

    def enter(self, player):
        player.move_to(self.name)
        return f"Вы перешли в модуль: {self.name}."

    def __str__(self):
        return f"Модуль: {self.name} | Температура: {self.temperature} °C"

    def __lt__(self, other):
        if not isinstance(other, Module):
            return NotImplemented
        return self.temperature < other.temperature


class HeatedModule(Module):
    NORMAL_COLD = 1

    def __init__(self, name, temperature, heating=False):
        super().__init__(name, temperature)
        if not isinstance(heating, bool):
            raise ValueError("Статус отопления должен быть логическим.")
        self._heating = heating

    @property
    def heating(self):
        return self._heating

    def turn_on_heating(self):
        self._heating = True

    def cool_if_unheated(self):
        if not self.heating:
            self.change_temperature(-self.NORMAL_COLD)

    @property
    def working(self):
        # Обычное помещение получает тепло, но само его не вырабатывает.
        return False

    def enter(self, player):
        message = super().enter(player)
        self.cool_if_unheated()
        return message


class DieselModule(HeatedModule):
    """Дизельная с генератором, который обогревает всю станцию."""

    def __init__(self, temperature, heating=False):
        super().__init__("diesel", temperature, heating)

    @property
    def working(self):
        return self.heating

    def enter(self, player):
        message = super().enter(player)
        if not self.working and player.has_item("fuel"):
            message += " Чтобы запустить генератор, введите use fuel."
        return message
