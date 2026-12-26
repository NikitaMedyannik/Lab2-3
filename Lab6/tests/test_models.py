import pytest

from models import DieselModule, HeatedModule, Item, Module, Player


def test_str():
    assert str(Item("fuel")) == "fuel"
    assert str(Module("lab", -12)) == "Модуль: lab | Температура: -12 °C"
    player = Player()
    assert str(player) == "Инвентарь: пусто"
    player.add_item(Item("balloon"))
    assert str(player) == "Инвентарь: balloon"


def test_comparison():
    assert Item("fuel") == Item("fuel")
    assert Item("fuel") != Item("balloon")
    assert Module("lab", -12) < HeatedModule("living", -10)


def test_inventory_is_protected():
    player = Player()
    assert player.add_item(Item("fuel"))
    assert not player.add_item(Item("fuel"))
    assert player.has_item("fuel")
    with pytest.raises(AttributeError):
        player.inventory.append(Item("balloon"))
    with pytest.raises(AttributeError):
        player.inventory[0].name = "balloon"
    assert player.inventory == (Item("fuel"),)
    assert player.remove_item("fuel")
    assert not player.remove_item("fuel")
    assert player.inventory == ()


def test_temperature_property_and_limit():
    room = Module("lab", -12)
    with pytest.raises(AttributeError):
        room.temperature = 10
    room.change_temperature(3)
    assert room.temperature == -9
    room.change_temperature(-100)
    assert room.temperature == Module.MIN_TEMP == -30
    assert Module("exit", -31).temperature == -30


@pytest.mark.parametrize("value", [True, "холодно", None, float("nan"), float("inf")])
def test_bad_temperature(value):
    room = Module("lab", -12)
    with pytest.raises(ValueError):
        room.change_temperature(value)
    assert room.temperature == -12


@pytest.mark.parametrize("heating, expected", [(False, -13), (True, -12)])
def test_heated_module_enter(heating, expected):
    player = Player()
    room = HeatedModule("lab", -12, heating)
    assert isinstance(room, Module)
    room.enter(player)
    assert room.temperature == expected
    assert player.module == "lab"


@pytest.mark.parametrize("room, expected, hint", [
    (Module("lab", -10), -10, False),
    (HeatedModule("storage", -10), -11, False),
    (HeatedModule("hangar", -10, True), -10, False),
    (DieselModule(-10), -11, True),
    (DieselModule(-10, True), -10, False)
])
def test_polymorphic_enter(room, expected, hint):
    player = Player()
    player.add_item(Item("fuel"))
    message = room.enter(player)
    assert player.module == room.name
    assert room.temperature == expected
    assert ("use fuel" in message) == hint
