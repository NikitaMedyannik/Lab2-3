"""Карта станции, состояние игры и правила ходов."""

from models import DieselModule, HeatedModule, Item, Module, Player


class Station:
    START_MODULE = "living"
    WIN_MODULE = "exit"
    PURGA_COLD = 2
    BALLOON_WARMTH = 3

    def __init__(self, module=START_MODULE, temps=None, inventory=(),
                 heating=False, comm_lost=False):
        initial = {"living": -10, "lab": -12, "storage": -15,
                   "diesel": -18, "hangar": -20, "exit": -22}
        if temps is None:
            temps = initial
        if not isinstance(temps, dict) or set(temps) != set(initial):
            raise ValueError("Неверный список помещений.")
        if not isinstance(module, str) or module not in initial:
            raise ValueError("Неизвестный модуль станции.")
        if not isinstance(heating, bool) or not isinstance(comm_lost, bool):
            raise ValueError("Неверный статус отопления или связи.")

        self._modules = {}
        for name in initial:
            if name == "diesel":
                room = DieselModule(temps[name], heating)
            else:
                room = HeatedModule(name, temps[name], heating)
            self._modules[name] = room

        self._exits = {
            "living": {"north": "lab", "east": "storage"},
            "lab": {"south": "living", "east": "diesel"},
            "storage": {"west": "living", "north": "diesel"},
            "diesel": {"west": "lab", "south": "storage", "east": "hangar"},
            "hangar": {"west": "diesel", "north": "exit"},
            "exit": {"south": "hangar"}
        }
        # При загрузке игрок уже находится в комнате. Вход не повторяем.
        self._player = Player(module)
        for name in inventory:
            if not self.player.add_item(Item(name)):
                raise ValueError("Предмет повторяется.")
        if heating and self.player.has_item("fuel"):
            raise ValueError("Топливо уже использовано.")
        self._comm_lost = comm_lost

    @property
    def player(self):
        return self._player

    @property
    def current(self):
        return self._modules[self.player.module]

    @property
    def temperature(self):
        return self.current.temperature

    @property
    def temps(self):
        return {name: room.temperature for name, room in self._modules.items()}

    @property
    def heating(self):
        return self._modules["diesel"].working

    @property
    def comm_lost(self):
        return self._comm_lost

    @property
    def defeated(self):
        return self.temperature <= Module.MIN_TEMP

    def all_modules(self):
        return list(self._modules)

    def safe_modules(self):
        return [name for name in self._modules if name != self.WIN_MODULE]

    def modules_upper(self):
        return [name.upper() for name in self._modules]

    def working_modules(self):
        return [room.name for room in self._modules.values() if room.working]

    def unheated_modules(self):
        return [room.name for room in self._modules.values() if not room.heating]

    def cold_modules(self, threshold):
        return [room.name for room in self._modules.values()
                if room.temperature < threshold]

    def temperature_warnings(self, current_only=False):
        return [f"Внимание! Низкая температура в {name} ({self._modules[name].temperature} °C)."
                for name in self.cold_modules(Module.WARN_TEMP)
                if not current_only or name == self.player.module]

    def describe(self):
        name = self.player.module
        if name == "living":
            text = "Жилой модуль. Койки, стол, слабый свет."
        elif name == "lab":
            text = "Лаборатория. Приборы, мигающий монитор."
        elif name == "storage":
            taken = self.player.has_item("fuel") or self.heating
            text = "Склад. Пустые ящики." if taken else "Склад. В ящике канистра с топливом."
        elif name == "diesel":
            text = "Дизельная. " + ("Отопление включено." if self.heating
                                    else "Генератору нужно топливо.")
        elif name == "hangar":
            text = "Ангар. Стоит вездеход."
        else:
            text = "Шлюз и выход к вездеходу."
        return text + " Выходы: " + ", ".join(self._exits[name])

    def move(self, direction):
        destination = self._exits[self.player.module].get(direction)
        if destination is None:
            return None
        # Один вызов для всех помещений. Реализацию enter выбирает сам объект.
        return self._modules[destination].enter(self.player)

    def take_fuel(self):
        if self.player.module != "storage" or self.heating:
            return False
        if not self.player.add_item(Item("fuel")):
            return False
        self.current.cool_if_unheated()
        return True

    def use_fuel(self):
        if self.player.module != "diesel":
            return "Топливо можно использовать только в дизельной (diesel)."
        if self.heating:
            return "Топливо уже использовано."
        if not self.player.remove_item("fuel"):
            return "Сначала возьмите топливо на складе (storage)."
        for room in self._modules.values():
            room.turn_on_heating()
        return "Вы залили топливо в генератор и включили отопление!"

    def use_balloon(self):
        if not self.player.remove_item("balloon"):
            return False
        self.current.change_temperature(self.BALLOON_WARMTH)
        return True

    def apply_event(self, event):
        if event == "purga":
            self.current.change_temperature(-self.PURGA_COLD)
            return "ПУРГА! Ветер срывает остатки тепла, температура резко падает."
        if event == "balloon" and self.player.add_item(Item("balloon")):
            return "Вы нашли газовый баллон! Чтобы согреться, введите use balloon."
        if event == "comm_lost":
            self._comm_lost = True
            return "ОБРЫВ СВЯЗИ! Следующая игровая команда не пройдёт."
        return ""

    def skip_turn(self):
        if self.comm_lost:
            self._comm_lost = False
            self.current.cool_if_unheated()
