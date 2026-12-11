"""Точка входа: квест «Научная станция в Антарктиде» (ЛР4, вариант 15)."""

import random
import station

# Фиксированный seed — воспроизводимость случайных событий при отладке.
random.seed(42)


def print_intro():
    """Печатает заставку игры."""
    print("=" * 60)
    print("НАУЧНАЯ СТАНЦИЯ В АНТАРКТИДЕ")
    print("=" * 60)
    print("Вы очнулись в жилом модуле. Температура падает.")
    print("Включите отопление и доберитесь до вездехода!")
    print("Введите 'help' для списка команд.")


def print_status(module, temps, active):
    """Печатает текущее состояние игрока."""
    heating = "ВКЛ" if "diesel" in active else "ВЫКЛ"
    print("Текущий модуль: " + module
          + " | Температура: " + str(temps[module]) + "C"
          + " | Отопление: " + heating)


def end_turn(module, temps, active, balloon_taken):
    """Обрабатывает случайное событие и остывание текущего помещения.

    Возвращает (balloon_taken, comm_lost).
    """
    event = station.random_event()
    comm_lost = False

    if event == "purga":
        station.apply_purga(temps, module)
    elif event == "balloon":
        if not balloon_taken:
            print("Вам удалось найти газовый баллон! Используйте его: use balloon.")
            balloon_taken = True
    elif event == "comm_lost":
        print("ОБРЫВ СВЯЗИ! Рация молчит: следующая команда не пройдёт.")
        comm_lost = True

    if "diesel" not in active:
        station.cool_down(temps, module)

    print_status(module, temps, active)
    return balloon_taken, comm_lost


def check_defeat(module, temps, running):
    """Проверяет поражение от холода."""
    if temps[module] <= station.MIN_TEMP:
        print("Температура упала до критического значения. Вы замёрзли...")
        print("ПОРАЖЕНИЕ.")
        return False
    return running


def handle_go(command, module, temps, active, balloon_taken):
    """Команда go: перемещение между модулями."""
    direction = command[3:].strip()
    if direction == "":
        print("Укажите направление: go north/south/east/west")
        return module, balloon_taken, False

    new_module = station.move(module, direction)
    if new_module is None:
        print("Нельзя пойти на " + direction + " из " + module + ".")
        return module, balloon_taken, False

    print("Вы перешли в модуль: " + new_module + ".")
    balloon_taken, comm_lost = end_turn(new_module, temps, active, balloon_taken)
    return new_module, balloon_taken, comm_lost


def handle_take(command, module, temps, active, fuel_taken, balloon_taken):
    """Команда take: подбор предметов."""
    item = command[5:].strip()
    if item == "":
        print("Укажите предмет: take <item>")
        return fuel_taken, balloon_taken, False

    if item == "fuel" and module == "storage" and not fuel_taken:
        fuel_taken = True
        print("Вы подобрали: fuel.")
        balloon_taken, comm_lost = end_turn(module, temps, active, balloon_taken)
    else:
        print("Здесь нет предмета: " + item + ".")
        comm_lost = False
    return fuel_taken, balloon_taken, comm_lost


def handle_use(command, module, temps, active, fuel_taken, fuel_used, balloon_taken):
    """Команда use: использование предметов."""
    item = command[4:].strip()
    if item == "":
        print("Укажите предмет: use <item>")
        return fuel_used, balloon_taken

    if item == "fuel":
        if module != "diesel":
            print("Топливо можно использовать только в дизельной (diesel).")
        elif fuel_used:
            print("Топливо уже использовано.")
        elif not fuel_taken:
            print("У вас нет топлива. Сначала подберите его в storage.")
        else:
            fuel_used = True
            station.turn_on(active, "diesel")
            print("Вы залили топливо в генератор и включили отопление! Стало теплее.")
        return fuel_used, balloon_taken

    if item == "balloon":
        if not balloon_taken:
            print("У вас нет баллона. Его можно случайно найти во время ходьбы по станции.")
        else:
            balloon_taken = False
            temps[module] += station.BALLOON_WARMTH
            print("Вы открыли клапан баллона и погрелись. Стало теплее!")
            print_status(module, temps, active)
        return fuel_used, balloon_taken

    print("Непонятно, как использовать: " + item + ".")
    return fuel_used, balloon_taken


def main():
    # Копии структур нужны, чтобы состояние игры не меняло исходные данные модуля.
    temps = station.temps.copy()
    modules = station.modules.copy()
    active = station.active.copy()

    module = station.START_MODULE
    fuel_taken = False
    fuel_used = False
    balloon_taken = False
    comm_lost = False
    running = True

    print_intro()
    print_status(module, temps, active)

    while running:
        command = input("\n> ").strip().lower()

        if command == "":
            print("Введите команду (help — список команд).")
            continue

        # Обрыв связи: следующая непустая команда пропускается.
        if comm_lost:
            print("Обрыв связи: команда не дошла. Ход пропущен.")
            comm_lost = False
            if "diesel" not in active:
                station.cool_down(temps, module)
            print_status(module, temps, active)
            running = check_defeat(module, temps, running)
            continue

        if command == "help":
            station.show_help()
            continue

        if command == "look":
            station.describe(module, "diesel" in active, fuel_taken)
            print_status(module, temps, active)
            continue

        if command == "go" or command.startswith("go "):
            module, balloon_taken, comm_lost = handle_go(
                command, module, temps, active, balloon_taken)
            running = check_defeat(module, temps, running)
            continue

        if command == "take" or command.startswith("take "):
            fuel_taken, balloon_taken, comm_lost = handle_take(
                command, module, temps, active, fuel_taken, balloon_taken)
            running = check_defeat(module, temps, running)
            continue

        if command == "use" or command.startswith("use "):
            fuel_used, balloon_taken = handle_use(
                command, module, temps, active, fuel_taken, fuel_used, balloon_taken)
            running = check_defeat(module, temps, running)
            continue

        if command == "exit":
            if module != station.WIN_MODULE:
                print("Выйти из станции можно только из шлюза (exit).")
                continue
            if "diesel" not in active:
                print("Отопление не включено! Вездеход не заведётся, вы замёрзнете.")
                continue
            print("Вы добрались до вездехода и уехали в безопасное место!")
            print("ПОБЕДА!")
            running = False
            continue

        print("Неизвестная команда: " + command + ". Введите help.")

    # Примеры списковых включений из требований ЛР4:
    basic = [m for m in modules]                         # базовое
    simple = [m for m in modules if m != "exit"]         # простое условие
    full = [m for m, t in temps.items() if t < -20]      # полное условие
    same_length = [m.upper() for m in modules]           # длина как у исходного списка
    other_length = [m for m in modules if m in active]   # может быть другой длины

    # Эти же операции оформлены отдельными функциями в station.py:
    cold = station.cold_modules(temps, -20)
    upper = station.modules_upper(modules)
    _ = (basic, simple, full, same_length, other_length, cold, upper)


if __name__ == "__main__":
    main()
