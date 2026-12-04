"""Точка входа: квест "Научная станция в Антарктиде" (ЛР3, вариант 15)."""

import random

import station

# Фиксированный seed — воспроизводимость случайных событий при отладке
random.seed(42)


def print_intro():
    """Печатает заставку игры."""
    print("=" * 60)
    print("НАУЧНАЯ СТАНЦИЯ В АНТАРКТИДЕ")
    print("=" * 60)
    print("Вы очнулись в жилом модуле. Температура падает.")
    print("Включите отопление и доберитесь до вездехода!")
    print("Введите 'help' для списка команд.")


def print_status(module, temp, heating):
    """Печатает текущее состояние игрока."""
    print("Текущий модуль: " + module
          + " | Температура: " + str(temp) + "C"
          + " | Отопление: " + ("ВКЛ" if heating else "ВЫКЛ"))


def end_turn(module, temp, heating, balloon_taken):
    """Завершение хода: случайное событие и остывание станции.

    Возвращает (temp, balloon_taken, comm_lost).
    """
    event = station.random_event()
    comm_lost = False

    if event == "purga":
        temp = station.apply_purga(temp)
    elif event == "balloon":
        if not balloon_taken:
            print("Вам удалось найти газовый баллон! Используйте его: use balloon.")
            balloon_taken = True
    elif event == "comm_lost":
        print("ОБРЫВ СВЯЗИ! Рация молчит: следующая команда не пройдёт.")
        comm_lost = True

    if not heating:
        temp = station.cool_down(temp)
    print_status(module, temp, heating)
    return temp, balloon_taken, comm_lost


def check_defeat(temp, running):
    """Проверяет поражение от холода. Возвращает False, если игра окончена."""
    if temp <= station.MIN_TEMP:
        print("Температура упала ниже нуля. Вы замёрзли...")
        print("ПОРАЖЕНИЕ.")
        return False
    return running


def handle_go(command, module, temp, heating, balloon_taken):
    """Команда go: перемещение между модулями."""
    direction = command[3:].strip()
    if direction == "":
        print("Укажите направление: go north/south/east/west")
        return module, temp, balloon_taken, False

    new_module = station.move(module, direction)
    if new_module is None:
        print("Нельзя пойти на " + direction + " из " + module + ".")
        return module, temp, balloon_taken, False

    print("Вы перешли в модуль: " + new_module + ".")
    temp, balloon_taken, comm_lost = end_turn(new_module, temp, heating, balloon_taken)
    return new_module, temp, balloon_taken, comm_lost


def handle_take(command, module, temp, heating, fuel_taken, balloon_taken):
    """Команда take: подбор предметов."""
    item = command[5:].strip()
    if item == "":
        print("Укажите предмет: take <item>")
        return fuel_taken, temp, balloon_taken, False

    if item == "fuel" and module == "storage" and not fuel_taken:
        fuel_taken = True
        print("Вы подобрали: fuel.")
        temp, balloon_taken, comm_lost = end_turn(module, temp, heating, balloon_taken)
    else:
        print("Здесь нет предмета: " + item + ".")
        comm_lost = False
    return fuel_taken, temp, balloon_taken, comm_lost


def handle_use(command, module, temp, heating, fuel_taken, fuel_used, balloon_taken):
    """Команда use: использование предметов."""
    item = command[4:].strip()
    if item == "":
        print("Укажите предмет: use <item>")
        return temp, heating, fuel_taken, fuel_used, balloon_taken

    if item == "fuel":
        if module != "diesel":
            print("Топливо можно использовать только в дизельной (diesel).")
        elif fuel_used:
            print("Топливо уже использовано.")
        elif not fuel_taken:
            print("У вас нет топлива. Сначала подберите его в storage.")
        else:
            fuel_used = True
            heating = True
            print("Вы залили топливо в генератор и включили отопление! Стало теплее.")
        return temp, heating, fuel_taken, fuel_used, balloon_taken

    if item == "balloon":
        if not balloon_taken:
            print("У вас нет баллона. Его можно случайно найти во время ходьбы по станции.")
        else:
            balloon_taken = False
            temp = station.cool_down(temp, -station.BALLOON_WARMTH)
            print("Вы открыли клапан баллона и погрелись. Стало теплее!")
            print_status(module, temp, heating)
        return temp, heating, fuel_taken, fuel_used, balloon_taken

    print("Непонятно, как использовать: " + item + ".")
    return temp, heating, fuel_taken, fuel_used, balloon_taken


def main():
    module = station.START_MODULE
    temp = station.START_TEMP
    heating = False
    fuel_taken = False
    fuel_used = False
    balloon_taken = False
    comm_lost = False
    running = True

    print_intro()
    print_status(module, temp, heating)

    while running:
        command = input("\n> ").strip().lower()

        # Пустая строка — просто пропускаем без штрафа
        if command == "":
            print("Введите команду (help — список команд).")
            continue

        # Обрыв связи: ход пропускается
        if comm_lost:
            print("Обрыв связи: команда не дошла. Ход пропущен.")
            comm_lost = False
            if not heating:
                temp = station.cool_down(temp)
            print_status(module, temp, heating)
            running = check_defeat(temp, running)
            continue

        # ---------- help ----------
        if command == "help":
            station.show_help()
            continue

        # ---------- look ----------
        if command == "look":
            station.describe(module, heating, fuel_taken)
            print_status(module, temp, heating)
            continue

        # ---------- go ----------
        if command == "go" or command.startswith("go "):
            module, temp, balloon_taken, comm_lost = handle_go(
                command, module, temp, heating, balloon_taken)
            running = check_defeat(temp, running)
            continue

        # ---------- take ----------
        if command == "take" or command.startswith("take "):
            fuel_taken, temp, balloon_taken, comm_lost = handle_take(
                command, module, temp, heating, fuel_taken, balloon_taken)
            running = check_defeat(temp, running)
            continue

        # ---------- use ----------
        if command == "use" or command.startswith("use "):
            temp, heating, fuel_taken, fuel_used, balloon_taken = handle_use(
                command, module, temp, heating, fuel_taken, fuel_used, balloon_taken)
            continue

        # ---------- exit ----------
        if command == "exit":
            if module != station.WIN_MODULE:
                print("Выйти из станции можно только из шлюза (exit).")
                continue
            if not heating:
                print("Отопление не включено! Вездеход не заведётся, вы замёрзнете.")
                continue
            print("Вы добрались до вездехода и уехали в безопасное место!")
            print("ПОБЕДА!")
            running = False
            continue

        # ---------- неизвестная команда ----------
        print("Неизвестная команда: " + command + ". Введите help.")


if __name__ == "__main__":
    main()
