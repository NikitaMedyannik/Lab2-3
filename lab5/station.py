"""ЛР5, вариант 15. Помещения и события на станции в Антарктиде."""

import random

modules = ["living", "lab", "storage", "diesel", "hangar", "exit"]
temps = {"living": -10, "lab": -12, "storage": -15,
         "diesel": -18, "hangar": -20, "exit": -22}
active = set()

START_MODULE = "living"
WIN_MODULE = "exit"
MIN_TEMP = -30
WARN_TEMP = -20

P_PURGA = 0.15
P_BALLOON = 0.10
P_COMM_LOST = 0.10
PURGA_COLD = 2
BALLOON_WARMTH = 3
NORMAL_COLD = 1

# По этой карте определяем переходы и выводим доступные направления.
exits = {
    "living": {"north": "lab", "east": "storage"},
    "lab": {"south": "living", "east": "diesel"},
    "storage": {"west": "living", "north": "diesel"},
    "diesel": {"west": "lab", "south": "storage", "east": "hangar"},
    "hangar": {"west": "diesel", "north": "exit"},
    "exit": {"south": "hangar"}
}


def all_modules(modules):
    return [m for m in modules]


def safe_modules(modules):
    return [m for m in modules if m != WIN_MODULE]


def cold_modules(temps, threshold):
    return [m for m, t in temps.items() if t < threshold]


def modules_upper(modules):
    return [m.upper() for m in modules]


def working_modules(pairs):
    """Каждая пара содержит название модуля и его статус (True или False)."""
    return [module for module, status in pairs if status]


def active_modules(modules, active):
    pairs = [[m, m in active] for m in modules]
    return working_modules(pairs)


def unheated_modules(modules, heated):
    return [m for m in modules if m not in heated]


def usable_items(inventory, module):
    # Баллон можно открыть везде, а топливо подходит только для дизельной.
    items = [item if item == "balloon" or (item == "fuel" and module == "diesel")
             else None for item in inventory]
    return [item for item in items if item is not None]


def temperature_warnings(temps):
    return [f"Внимание! Низкая температура в {m} ({temps[m]} °C)."
            for m in cold_modules(temps, WARN_TEMP)]


def turn_on(active, m):
    active.add(m)
    return active


def show_help():
    print("""Доступные команды:
  help              - показать помощь
  look              - осмотреть модуль, проверить станцию и инвентарь
  go <направление>  - перейти (north/south/east/west)
  take fuel         - взять топливо на складе
  use <предмет>     - использовать fuel или balloon
  save              - сохранить игру
  load              - загрузить игру
  exit              - покинуть станцию через шлюз""")


def describe(module, heating=False, fuel_taken=False):
    if module == "living":
        text = "Жилой модуль. Койки, стол, слабый свет."
    elif module == "lab":
        text = "Лаборатория. Приборы, мигающий монитор."
    elif module == "storage":
        text = "Склад. Пустые ящики." if fuel_taken else "Склад. В ящике канистра с топливом."
    elif module == "diesel":
        text = "Дизельная. " + ("Отопление включено." if heating else "Генератору нужно топливо.")
    elif module == "hangar":
        text = "Ангар. Стоит вездеход."
    elif module == WIN_MODULE:
        text = "Шлюз и выход к вездеходу."
    else:
        print("Неизвестный модуль.")
        return
    print(text, "Выходы:", ", ".join(exits[module]))


def move(module, direction):
    return exits.get(module, {}).get(direction)


def cool_down(temps, module, amount=NORMAL_COLD):
    temps[module] -= amount
    return temps[module]


def random_event():
    roll = random.random()
    if roll < P_PURGA:
        return "purga"
    if roll < P_PURGA + P_BALLOON:
        return "balloon"
    if roll < P_PURGA + P_BALLOON + P_COMM_LOST:
        return "comm_lost"
    return "none"


def apply_purga(temps, module):
    print("ПУРГА! Ветер срывает остатки тепла, температура резко падает.")
    return cool_down(temps, module, PURGA_COLD)
