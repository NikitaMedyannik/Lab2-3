import pytest

from station import Station


def test_module_lists():
    station = Station()
    names = ["living", "lab", "storage", "diesel", "hangar", "exit"]
    assert station.all_modules() == names
    assert station.safe_modules() == names[:-1]
    assert station.modules_upper() == [name.upper() for name in names]
    assert station.cold_modules(-20) == ["exit"]
    assert station.cold_modules(-25) == []


def test_station_instances_are_independent():
    first = Station()
    second = Station()
    first.move("east")
    first.take_fuel()
    snapshot = first.temps
    snapshot["storage"] = 20
    assert first.temperature == -17
    assert second.temps["storage"] == -15
    assert second.player.inventory == ()


def test_describe_and_take_fuel_once():
    station = Station()
    assert not station.take_fuel()
    station.move("east")
    assert "канистра с топливом" in station.describe()
    assert station.take_fuel()
    assert "Пустые ящики" in station.describe()
    assert not station.take_fuel()
    assert station.temperature == -17


def test_turn_on():
    station = Station(module="storage")
    station.take_fuel()
    station.use_fuel()
    assert not station.heating
    assert station.player.has_item("fuel")
    assert "use fuel" in station.move("north")
    assert station.temperature == -19
    station.use_fuel()
    assert station.heating
    assert station.working_modules() == ["diesel"]
    assert not station.player.has_item("fuel")
    station.move("south")
    assert station.temperature == -16
    assert not station.take_fuel()


@pytest.mark.parametrize("temperature, defeated", [(-29, False), (-30, True), (-31, True)])
def test_defeat(temperature, defeated):
    station = Station()
    station.current.change_temperature(temperature - station.temperature)
    assert station.defeated is defeated


def test_balloon_and_purga():
    station = Station()
    station.apply_event("purga")
    assert station.temperature == -12
    station.apply_event("balloon")
    station.apply_event("balloon")
    assert station.use_balloon()
    assert station.temperature == -9
    assert not station.use_balloon()


@pytest.mark.parametrize("heating, expected", [(False, -11), (True, -10)])
def test_lost_connection(heating, expected):
    station = Station(heating=heating)
    station.apply_event("comm_lost")
    assert station.comm_lost
    station.skip_turn()
    assert not station.comm_lost
    assert station.temperature == expected
