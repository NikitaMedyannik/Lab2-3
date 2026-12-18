import pytest
import main
import station


def test_cold_modules():
    temps = {"living": -10, "lab": -25, "diesel": -30}
    assert station.cold_modules(temps, -20) == ["lab", "diesel"]


def test_describe(capsys):
    station.describe("storage", fuel_taken=False)
    output = capsys.readouterr().out
    assert "канистра с топливом" in output

    station.describe("storage", fuel_taken=True)
    output = capsys.readouterr().out
    assert "Пустые ящики" in output


def test_turn_on():
    active = set()
    result = station.turn_on(active, "diesel")
    assert "diesel" in active
    assert result is active


def test_modules_upper():
    modules = ["living", "lab", "storage"]
    assert station.modules_upper(modules) == ["LIVING", "LAB", "STORAGE"]


def test_cold_modules_empty():
    temps = {"living": -5, "lab": -10}
    assert station.cold_modules(temps, -20) == []


def test_all_modules():
    assert station.all_modules(["living", "lab"]) == ["living", "lab"]


def test_safe_modules():
    assert station.safe_modules(["living", "exit", "lab"]) == ["living", "lab"]


def test_active_modules():
    assert station.active_modules(
        ["living", "lab", "diesel"], {"diesel"}
    ) == ["diesel"]


@pytest.mark.parametrize("temperature, running", [(-29, True), (-30, False), (-31, False)])
def test_check_defeat(temperature, running):
    assert main.check_defeat("lab", {"lab": temperature}, True) == running
