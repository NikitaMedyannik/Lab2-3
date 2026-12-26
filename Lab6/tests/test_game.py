import pytest

from game import Game


@pytest.mark.parametrize("command, message", [
    ("", "Введите команду"), ("???", "Неизвестная команда"),
    ("go", "Укажите направление"), ("go west", "Нельзя пройти"),
    ("take", "Укажите предмет"), ("take key", "Здесь нет"),
    ("use", "Укажите предмет"), ("use balloon", "нет баллона"),
    ("exit", "только из шлюза")
])
def test_invalid_command(command, message, capsys):
    game = Game()
    assert game.execute(command)
    assert message in capsys.readouterr().out
    assert game.station.player.module == "living"
    assert game.station.temperature == -10


def test_win_with_connection_loss(monkeypatch, capsys):
    game = Game()
    commands = iter(["look", " GO  east ", "take fuel", "go north", "use fuel",
                     "use fuel", "go east", "go north", "exit"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(commands))
    game.run()
    output = capsys.readouterr().out
    assert "Ход пропущен" in output
    assert "ПОБЕДА" in output
    assert game.station.temps["storage"] == -19
    assert game.station.temps["diesel"] == -20
    assert game.station.temperature == -22


def test_exit_without_heating(monkeypatch, capsys):
    game = Game()
    monkeypatch.setattr(game, "random_event", lambda: "none")
    for direction in ["east", "north", "east", "north"]:
        game.execute("go " + direction)
    assert game.execute("exit")
    assert "Без отопления" in capsys.readouterr().out


def test_defeat(monkeypatch, capsys):
    game = Game()
    monkeypatch.setattr(game, "random_event", lambda: "purga")
    for command in ["go east", "go north", "go east", "go north",
                    "go south", "go north", "go south"]:
        assert game.execute(command)
    assert not game.execute("go north")
    assert "ПОРАЖЕНИЕ" in capsys.readouterr().out


def test_quit():
    assert not Game().execute("quit")
