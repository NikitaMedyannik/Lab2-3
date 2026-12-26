import json

import pytest

from game import Game
from station import Station
from storage import SaveManager


@pytest.fixture
def save_path(tmp_path):
    return tmp_path / "antarctica_save.json"


@pytest.mark.parametrize("temperature, inventory, heating, comm_lost", [
    (-29, ["fuel"], False, True),
    (-20, ["balloon"], True, False),
    (-5, ["fuel", "balloon"], False, False),
    (0, [], True, True),
    (5, [], False, False)
])
def test_save_load(save_path, temperature, inventory, heating, comm_lost):
    saves = SaveManager(save_path)
    temps = Station().temps
    temps["lab"] = temperature
    station = Station("lab", temps, inventory, heating, comm_lost)
    saves.save(station)
    loaded = saves.load()
    assert loaded.player.module == "lab"
    assert loaded.temperature == temperature
    assert loaded.temps == temps
    assert [item.name for item in loaded.player.inventory] == inventory
    assert loaded.heating is heating
    assert loaded.comm_lost is comm_lost


def test_lab5_format(save_path):
    data = {
        "module": "diesel",
        "temperature": -20,
        "temps": {"living": -10, "lab": -12, "storage": -19,
                  "diesel": -20, "hangar": -20, "exit": -22},
        "inventory": ["fuel"],
        "heating": False,
        "comm_lost": False
    }
    save_path.write_text(json.dumps(data), encoding="utf-8")
    saves = SaveManager(save_path)
    station = saves.load()
    saves.save(station)
    assert json.loads(save_path.read_text(encoding="utf-8")) == data
    station.use_fuel()
    assert station.heating


def test_overwrite(save_path):
    saves = SaveManager(save_path)
    saves.save(Station(module="storage", inventory=["fuel"], comm_lost=True))
    saves.save(Station(module="diesel", heating=True))
    station = saves.load()
    assert station.player.module == "diesel"
    assert not station.player.inventory
    assert station.heating and not station.comm_lost


def test_bad_json(save_path):
    save_path.write_text('{"module":', encoding="utf-8")
    with pytest.raises(json.JSONDecodeError):
        SaveManager(save_path).load()


@pytest.mark.parametrize("key, value", [
    ("module", "unknown"), ("temps", {}), ("temperature", "холодно"),
    ("temperature", -25), ("inventory", ["key"]), ("inventory", "fuel"),
    ("inventory", ["fuel", "fuel"]), ("heating", "да"), ("comm_lost", 1)
])
def test_wrong_data(save_path, key, value):
    saves = SaveManager(save_path)
    saves.save(Station())
    data = json.loads(save_path.read_text(encoding="utf-8"))
    data[key] = value
    save_path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError):
        saves.load()


def test_no_file(save_path):
    with pytest.raises(FileNotFoundError):
        SaveManager(save_path).load()


def test_failed_load_keeps_current_game(save_path, capsys):
    game = Game(save_path)
    game.execute("go east")
    before = game.station
    save_path.write_text('{"module":', encoding="utf-8")
    assert game.execute("load")
    assert "Не удалось прочитать" in capsys.readouterr().out
    assert game.station is before
    assert game.station.player.module == "storage"


def test_save_load_does_not_spend_turn(save_path):
    game = Game(save_path)
    game.station.apply_event("comm_lost")
    game.execute("save")
    assert game.station.comm_lost
    game.execute("go east")
    assert not game.station.comm_lost
    assert game.station.temperature == -11
    game.execute("load")
    assert game.station.comm_lost
    assert game.station.temperature == -10
