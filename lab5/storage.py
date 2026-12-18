"""Сохранение и загрузка состояния станции."""

import json
import math
import station

SAVE_FILE = "antarctica_save.json"


def save_game(module, temps, inventory, heating, comm_lost, filename=SAVE_FILE):
    data = {
        "module": module,
        "temperature": temps[module],
        "temps": temps,
        "inventory": inventory,
        "heating": heating,
        "comm_lost": comm_lost
    }
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


def load_game(filename=SAVE_FILE):
    with open(filename, encoding="utf-8") as file:
        data = json.load(file)

    # Проверяем данные до того, как изменим текущую игру.
    if not isinstance(data, dict) or data.get("module") not in station.modules:
        raise ValueError("Неизвестный модуль станции.")

    temps = data.get("temps")
    if not isinstance(temps, dict) or set(temps) != set(station.modules):
        raise ValueError("Неверный список помещений.")
    for t in list(temps.values()) + [data.get("temperature")]:
        if type(t) is int:
            continue
        if type(t) is not float or not math.isfinite(t):
            raise ValueError("Температура должна быть числом.")
    if data.get("temperature") != temps[data["module"]]:
        raise ValueError("Температура модуля не совпадает с сохранённой.")

    items = data.get("inventory")
    if not isinstance(items, list) or any(i not in ("fuel", "balloon") for i in items):
        raise ValueError("Неверный инвентарь.")
    if not isinstance(data.get("heating"), bool) or not isinstance(data.get("comm_lost"), bool):
        raise ValueError("Неверный статус отопления или связи.")
    if len(items) != len(set(items)) or (data["heating"] and "fuel" in items):
        raise ValueError("Предмет уже получен или использован.")
    return data
