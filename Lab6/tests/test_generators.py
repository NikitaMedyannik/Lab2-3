import pytest

from station import Station


@pytest.mark.parametrize("heating, expected", [(False, []), (True, ["diesel"])])
def test_working_modules(heating, expected):
    assert Station(heating=heating).working_modules() == expected


def test_unheated_modules():
    station = Station(module="diesel", inventory=["fuel"])
    assert station.unheated_modules() == station.all_modules()
    station.use_fuel()
    assert station.unheated_modules() == []


@pytest.mark.parametrize("module, inventory, expected", [
    ("diesel", ["fuel", "balloon"], ["fuel", "balloon"]),
    ("lab", ["fuel", "balloon"], ["balloon"]),
    ("storage", ["fuel"], []),
    ("diesel", [], [])
])
def test_usable_items(module, inventory, expected):
    station = Station(module=module, inventory=inventory)
    assert station.player.usable_items() == expected


@pytest.mark.parametrize("temperature, count", [
    (5, 0), (-10, 0), (-20, 0), (-21, 1), (-30, 1)
])
def test_temperature_warnings(temperature, count):
    station = Station(module="lab")
    station.current.change_temperature(temperature - station.temperature)
    warnings = station.temperature_warnings(current_only=True)
    assert len(warnings) == count
    if count:
        assert "lab" in warnings[0]
        assert str(temperature) in warnings[0]


def test_warnings_only_for_cold_modules():
    station = Station(module="lab")
    station.current.change_temperature(-13)
    warnings = station.temperature_warnings()
    assert len(warnings) == 2
    assert "lab" in warnings[0]
    assert "exit" in warnings[1]
