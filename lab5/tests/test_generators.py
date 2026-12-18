import pytest
import station


@pytest.mark.parametrize("pairs, expected", [
    ([["living", True], ["lab", False], ["diesel", True]], ["living", "diesel"]),
    ([["lab", False], ["storage", False]], []),
    ([["diesel", True]], ["diesel"]),
    ([], [])
])
def test_working_modules(pairs, expected):
    assert station.working_modules(pairs) == expected


def test_unheated_modules():
    modules = ["living", "lab", "diesel"]
    assert station.unheated_modules(modules, ["lab"]) == ["living", "diesel"]
    assert station.unheated_modules(modules, modules) == []
    assert station.unheated_modules(modules, []) == modules


@pytest.mark.parametrize("module, inventory, expected", [
    ("diesel", ["fuel", "balloon"], ["fuel", "balloon"]),
    ("lab", ["fuel", "balloon"], ["balloon"]),
    ("storage", ["fuel"], []),
    ("diesel", [], [])
])
def test_usable_items(module, inventory, expected):
    assert station.usable_items(inventory, module) == expected


@pytest.mark.parametrize("temperature, count", [
    (5, 0), (-10, 0), (-20, 0), (-21, 1), (-30, 1)
])
def test_temperature_warnings(temperature, count):
    warnings = station.temperature_warnings({"lab": temperature})
    assert len(warnings) == count
    if count:
        assert "lab" in warnings[0]
        assert str(temperature) in warnings[0]


def test_warnings_only_for_cold_modules():
    temps = {"living": -10, "lab": -25, "hangar": -22}
    warnings = station.temperature_warnings(temps)
    assert len(warnings) == 2
    assert "lab" in warnings[0]
    assert "hangar" in warnings[1]
