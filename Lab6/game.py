"""Консольный интерфейс и главный игровой цикл."""

import random

from station import Station
from storage import SaveManager


class Game:
    P_PURGA = 0.15
    P_BALLOON = 0.10
    P_COMM_LOST = 0.10

    def __init__(self, filename=SaveManager.SAVE_FILE):
        self._station = Station()
        self._saves = SaveManager(filename)
        self._random = random.Random(42)

    @property
    def station(self):
        return self._station

    def print_status(self):
        heating = "ВКЛ" if self.station.heating else "ВЫКЛ"
        print(f"{self.station.current} | Отопление: {heating}")
        for warning in self.station.temperature_warnings(current_only=True):
            print(warning)

    def look(self):
        station = self.station
        print(station.describe())
        self.print_status()
        print("Работающие модули:", ", ".join(station.working_modules()) or "нет")
        print("Без отопления:", ", ".join(station.unheated_modules()) or "нет")
        print(station.player)
        print("Можно использовать здесь:", ", ".join(station.player.usable_items()) or "нет")

    @staticmethod
    def show_help():
        print("""Доступные команды:
  help              - показать помощь
  look              - осмотреть модуль, проверить станцию и инвентарь
  go <направление>  - перейти (north/south/east/west)
  take fuel         - взять топливо на складе
  use <предмет>     - использовать fuel или balloon
  save              - сохранить игру
  load              - загрузить игру
  exit              - покинуть станцию через шлюз
  quit              - завершить игру без сохранения""")

    def random_event(self):
        roll = self._random.random()
        if roll < self.P_PURGA:
            return "purga"
        if roll < self.P_PURGA + self.P_BALLOON:
            return "balloon"
        if roll < self.P_PURGA + self.P_BALLOON + self.P_COMM_LOST:
            return "comm_lost"
        return "none"

    def end_turn(self):
        # Обычное охлаждение уже учтено при входе или подборе топлива.
        message = self.station.apply_event(self.random_event())
        if message:
            print(message)
        self.print_status()

    def save(self):
        try:
            self._saves.save(self.station)
            print("Игра сохранена.")
        except OSError:
            print("Не удалось записать файл сохранения.")

    def load(self):
        try:
            self._station = self._saves.load()
        except FileNotFoundError:
            print("Сохранение не найдено.")
        except (OSError, ValueError):
            print("Не удалось прочитать сохранение. Проверьте файл.")
        else:
            print("Игра загружена. Связь:", "потеряна" if self.station.comm_lost else "есть")
            self.print_status()

    def handle_go(self, direction):
        if not direction:
            print("Укажите направление.")
            return
        message = self.station.move(direction)
        if message is None:
            print("Нельзя пройти в этом направлении.")
            return
        print(message)
        self.end_turn()

    def handle_take(self, item):
        if not item:
            print("Укажите предмет.")
        elif item == "fuel" and self.station.take_fuel():
            print("Вы подобрали топливо.")
            self.end_turn()
        else:
            print("Здесь нет такого предмета.")

    def handle_use(self, item):
        if item == "fuel":
            print(self.station.use_fuel())
        elif item == "balloon":
            if self.station.use_balloon():
                print("Вы открыли клапан баллона и погрелись.")
                self.print_status()
            else:
                print("У вас нет баллона.")
        else:
            print("Укажите предмет: use fuel или use balloon.")

    def execute(self, command):
        """Обрабатывает одну команду. False означает конец игры."""
        command = " ".join(command.lower().split())
        action, _, argument = command.partition(" ")

        # Служебные команды доступны даже при обрыве связи.
        if not command:
            print("Введите команду. Список команд — help.")
        elif command == "quit":
            print("Игра завершена.")
            return False
        elif command == "save":
            self.save()
        elif command == "load":
            self.load()
        elif self.station.comm_lost:
            print("Обрыв связи. Ход пропущен.")
            self.station.skip_turn()
            self.print_status()
        elif command == "help":
            self.show_help()
        elif command == "look":
            self.look()
        elif action == "go":
            self.handle_go(argument)
        elif action == "take":
            self.handle_take(argument)
        elif action == "use":
            self.handle_use(argument)
        elif command == "exit":
            if self.station.player.module != Station.WIN_MODULE:
                print("Выйти можно только из шлюза (exit).")
            elif not self.station.heating:
                print("Без отопления вездеход не заведётся!")
            else:
                print("Вы добрались до вездехода. ПОБЕДА!")
                return False
        else:
            print("Неизвестная команда. Введите help.")

        if self.station.defeated:
            print("Вы замёрзли. ПОРАЖЕНИЕ.")
            return False
        return True

    def run(self):
        print("НАУЧНАЯ СТАНЦИЯ В АНТАРКТИДЕ")
        print("Вы очнулись в жилом модуле. Температура падает.")
        print("Включите отопление и доберитесь до вездехода!")
        print("Введите help для списка команд.")
        self.print_status()
        while True:
            try:
                command = input("\n> ")
            except (EOFError, KeyboardInterrupt):
                print("\nИгра завершена.")
                break
            if not self.execute(command):
                break
