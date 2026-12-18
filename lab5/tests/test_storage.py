import json
import pytest
import station
import storage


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
    temps = station.temps.copy()
    temps["lab"] = temperature
    storage.save_game("lab", temps, inventory, heating, comm_lost, save_path)
    data = storage.load_game(save_path)
    assert data["module"] == "lab"
    assert data["temperature"] == temperature
    assert data["temps"] == temps
    assert data["inventory"] == inventory
    assert data["heating"] == heating
    assert data["comm_lost"] == comm_lost


def test_overwrite(save_path):
    storage.save_game("storage", station.temps, ["fuel"], False, True, save_path)
    storage.save_game("diesel", station.temps, [], True, False, save_path)
    data = storage.load_game(save_path)
    assert data["module"] == "diesel"
    assert data["inventory"] == []
    assert data["heating"] and not data["comm_lost"]


def test_bad_json(save_path):
    save_path.write_text('{"module":', encoding="utf-8")
    with pytest.raises(json.JSONDecodeError):
        storage.load_game(save_path)


@pytest.mark.parametrize("key, value", [
    ("module", "unknown"), ("temps", {}), ("temperature", "холодно"),
    ("inventory", ["key"]), ("heating", "да"), ("comm_lost", 1)
])
def test_wrong_data(save_path, key, value):
    storage.save_game("lab", station.temps, [], False, False, save_path)
    data = json.loads(save_path.read_text(encoding="utf-8"))
    data[key] = value
    save_path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError):
        storage.load_game(save_path)


def test_no_file(save_path):
    with pytest.raises(FileNotFoundError):
        storage.load_game(save_path)
