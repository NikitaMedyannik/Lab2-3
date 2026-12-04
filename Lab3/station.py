"""Модуль предметной области: научная станция в Антарктиде.

Модули станции, правила перемещения, температура и случайные события.
"""

import random

# ---------- Константы предметной области ----------
START_MODULE = "living"
START_TEMP = 10
MIN_TEMP = 0
WIN_MODULE = "exit"

P_PURGA = 0.15      # вероятность пурги за ход
P_BALLOON = 0.10    # вероятность найти газовый баллон
P_COMM_LOST = 0.10  # вероятность обрыва связи

PURGA_COLD = 2     # сколько тепла отнимает пурга
BALLOON_WARMTH = 3  # сколько тепла даёт газовый баллон


def show_help():
    """Печатает список доступных команд."""
    print("Доступные команды:")
    print("  help              - показать помощь")
    print("  look              - осмотреть модуль")
    print("  go <направление>  - перейти (north/south/east/west)")
    print("  take <предмет>    - подобрать предмет")
    print("  use <предмет>     - использовать предмет")
    print("  exit              - покинуть станцию (только в шлюзе)")


def describe(module, heating=False, fuel_taken=False):
    """Описывает текущий модуль станции.

    heating и fuel_taken заданы по умолчанию: без них описание неполное.
    """
    if module == "living":
        print("Жилой модуль. Койки, стол, слабый свет. Выходы: north, east.")
    elif module == "lab":
        print("Лаборатория. Приборы, мигающий монитор. Выходы: south, east.")
    elif module == "storage":
        if fuel_taken:
            print("Склад. Пустые ящики. Выходы: west, north.")
        else:
            print("Склад. Ящики, среди них канистра с топливом. Выходы: west, north.")
    elif module == "diesel":
        if heating:
            print("Дизельная. Генератор работает, отопление включено. Выходы: west, south, east.")
        else:
            print("Дизельная. Генератор, топливный бак. Нужно топливо. Выходы: west, south, east.")
    elif module == "hangar":
        print("Ангар. Стоит вездеход. Выходы: west, north.")
    elif module == WIN_MODULE:
        print("Шлюз и выход к вездеходу. Выходы: south.")
    else:
        print("Неизвестный модуль.")


def move(module, direction):
    """Правила перемещения между модулями.

    Возвращает название нового модуля или None, если переход невозможен.
    """
    if module == "living":
        if direction == "north":
            return "lab"
        if direction == "east":
            return "storage"
    elif module == "lab":
        if direction == "south":
            return "living"
        if direction == "east":
            return "diesel"
    elif module == "storage":
        if direction == "west":
            return "living"
        if direction == "north":
            return "diesel"
    elif module == "diesel":
        if direction == "west":
            return "lab"
        if direction == "south":
            return "storage"
        if direction == "east":
            return "hangar"
    elif module == "hangar":
        if direction == "west":
            return "diesel"
        if direction == "north":
            return WIN_MODULE
    elif module == WIN_MODULE:
        if direction == "south":
            return "hangar"
    return None


def cool_down(temp, amount=1):
    """Понижает температуру на amount за ход.

    amount задан по умолчанию; отрицательное значение греет станцию.
    """
    return temp - amount


def random_event():
    """Выбирает случайное событие за ход.

    Возвращает строку-код события: "purga", "balloon", "comm_lost" или "none".
    """
    roll = random.random()
    if roll < P_PURGA:
        return "purga"
    if roll < P_PURGA + P_BALLOON:
        return "balloon"
    if roll < P_PURGA + P_BALLOON + P_COMM_LOST:
        return "comm_lost"
    return "none"


def apply_purga(temp):
    """Случайное событие 'пурга': резкое похолодание."""
    print("ПУРГА! Ветер срывает остатки тепла, температура резко падает.")
    return cool_down(temp, PURGA_COLD)
