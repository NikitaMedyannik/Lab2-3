"""Сохранение станции в формате JSON из ЛР №5."""

import json
from pathlib import Path

from station import Station


class SaveManager:
    SAVE_FILE = "antarctica_save.json"

    def __init__(self, filename=SAVE_FILE):
        self._path = Path(filename)

    def save(self, station):
        data = {
            "module": station.player.module,
            "temperature": station.temperature,
            "temps": station.temps,
            "inventory": [item.name for item in station.player.inventory],
            "heating": station.heating,
            "comm_lost": station.comm_lost
        }
        with self._path.open("w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)

    def load(self):
        with self._path.open(encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            raise ValueError("Ожидался объект JSON.")
        module = data.get("module")
        temps = data.get("temps")
        temperature = data.get("temperature")
        if not isinstance(module, str) or not isinstance(temps, dict) or module not in temps:
            raise ValueError("Неизвестный модуль станции.")
        if type(temperature) not in (int, float) or temperature != temps[module]:
            raise ValueError("Неверная температура текущего модуля.")
        if not isinstance(data.get("inventory"), list):
            raise ValueError("Неверный инвентарь.")

        # Возвращаем новую станцию только после проверки всех её данных.
        return Station(module, temps, data["inventory"], data.get("heating"),
                       data.get("comm_lost"))
