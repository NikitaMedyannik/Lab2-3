"""Модуль предметной области: научная станция в Антарктиде.

ЛР4, вариант 15. Списки, словари, множества, генераторы и тесты PyTest.
"""

import random

# ---------- Структуры данных ЛР4 ----------

# Список всех помещений станции.
modules = ["living", "lab", "storage", "diesel", "hangar", "exit"]

# Словарь температур: ключ — помещение, значение — температура в нём.
temps = {
    "living": -10,
    "lab": -12,
    "storage": -15,
    "diesel": -18,
    "hangar": -20,
    "exit": -22,
}

# Множество включённых модулей. Отопление включается в дизельной.
active = set()

# ---------- Константы игры ----------

START_MODULE = "living"
MIN_TEMP = -30
WIN_MODULE = "exit"

P_PURGA = 0.15
P_BALLOON = 0.10
P_COMM_LOST = 0.10

PURGA_COLD = 2
BALLOON_WARMTH = 3
NORMAL_COLD = 1


def all_modules(modules):
    """Базовое списковое включение: копирует названия всех модулей."""
    return [m for m in modules]


def safe_modules(modules):
    """Списковое включение с простым условием."""
    return [m for m in modules if m != "exit"]


def cold_modules(temps, threshold):
    """Списковое включение с полным условием: холоднее заданного порога."""
    return [m for m, t in temps.items() if t < threshold]


def modules_upper(modules):
    """Возвращает названия всех модулей в верхнем регистре."""
    return [m.upper() for m in modules]


def active_modules(modules, active):
    """Возвращает только включённые модули (список может быть короче исходного)."""
    return [m for m in modules if m in active]


def turn_on(active, m):
    """Добавляет модуль m в множество включённых модулей.

    Функция изменяет переданное множество и возвращает его.
    """
    active.add(m)
    return active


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
    """Описывает текущий модуль станции."""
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
    """Возвращает новое помещение или None, если переход невозможен."""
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


def cool_down(temps, module, amount=NORMAL_COLD):
    """Понижает температуру указанного помещения на amount."""
    temps[module] -= amount
    return temps[module]


def random_event():
    """Возвращает код случайного события."""
    roll = random.random()
    if roll < P_PURGA:
        return "purga"
    if roll < P_PURGA + P_BALLOON:
        return "balloon"
    if roll < P_PURGA + P_BALLOON + P_COMM_LOST:
        return "comm_lost"
    return "none"


def apply_purga(temps, module):
    """Применяет пургу к температуре текущего помещения."""
    print("ПУРГА! Ветер срывает остатки тепла, температура резко падает.")
    return cool_down(temps, module, PURGA_COLD)
