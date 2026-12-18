"""ЛР5, вариант 15. Квест «Научная станция в Антарктиде»."""

import random
import station
import storage

def print_intro():
    print("НАУЧНАЯ СТАНЦИЯ В АНТАРКТИДЕ")
    print("Вы очнулись в жилом модуле. Температура падает.")
    print("Включите отопление и доберитесь до вездехода!")
    print("Введите help для списка команд.")


def print_status(module, temps, active):
    heating = "ВКЛ" if "diesel" in active else "ВЫКЛ"
    print(f"Модуль: {module} | Температура: {temps[module]} °C | Отопление: {heating}")
    for warning in station.temperature_warnings({module: temps[module]}):
        print(warning)


def look(module, temps, active, inventory):
    heating = "diesel" in active
    station.describe(module, heating, "fuel" in inventory or heating)
    print_status(module, temps, active)
    # Генератор в дизельной обогревает всю станцию.
    heated = station.modules if heating else []
    working = station.active_modules(station.modules, active)
    unheated = station.unheated_modules(station.modules, heated)
    items = station.usable_items(inventory, module)
    print("Работающие модули:", ", ".join(working) or "нет")
    print("Без отопления:", ", ".join(unheated) or "нет")
    print("Инвентарь:", ", ".join(inventory) or "пусто")
    print("Можно использовать здесь:", ", ".join(items) or "нет")


def end_turn(module, temps, active, balloon_taken):
    event = station.random_event()
    comm_lost = event == "comm_lost"
    if event == "purga":
        station.apply_purga(temps, module)
    elif event == "balloon" and not balloon_taken:
        print("Вы нашли газовый баллон! Чтобы согреться, введите use balloon.")
        balloon_taken = True
    elif comm_lost:
        print("ОБРЫВ СВЯЗИ! Следующая игровая команда не пройдёт.")

    if "diesel" not in active:
        station.cool_down(temps, module)
    print_status(module, temps, active)
    return balloon_taken, comm_lost


def check_defeat(module, temps, running):
    if temps[module] <= station.MIN_TEMP:
        print("Вы замёрзли. ПОРАЖЕНИЕ.")
        return False
    return running


def handle_go(command, module, temps, active, balloon_taken):
    direction = command[3:].strip()
    new_module = station.move(module, direction)
    if new_module is None:
        print("Нельзя пройти в этом направлении." if direction else "Укажите направление.")
        return module, balloon_taken, False
    print("Вы перешли в модуль:", new_module)
    balloon_taken, comm_lost = end_turn(new_module, temps, active, balloon_taken)
    return new_module, balloon_taken, comm_lost


def handle_take(command, module, temps, active, fuel_taken, balloon_taken):
    item = command[5:].strip()
    if item != "fuel" or module != "storage" or fuel_taken:
        print("Здесь нет такого предмета." if item else "Укажите предмет.")
        return fuel_taken, balloon_taken, False
    print("Вы подобрали топливо.")
    balloon_taken, comm_lost = end_turn(module, temps, active, balloon_taken)
    return True, balloon_taken, comm_lost


def handle_use(command, module, temps, active, fuel_taken, fuel_used, balloon_taken):
    item = command[4:].strip()
    if item == "fuel":
        if module != "diesel":
            print("Топливо можно использовать только в дизельной (diesel).")
        elif fuel_used:
            print("Топливо уже использовано.")
        elif not fuel_taken:
            print("Сначала возьмите топливо на складе (storage).")
        else:
            station.turn_on(active, "diesel")
            fuel_used = True
            print("Вы залили топливо в генератор и включили отопление!")
    elif item == "balloon":
        if balloon_taken:
            balloon_taken = False
            temps[module] += station.BALLOON_WARMTH
            print("Вы открыли клапан баллона и погрелись.")
            print_status(module, temps, active)
        else:
            print("У вас нет баллона.")
    else:
        print("Укажите предмет: use fuel или use balloon.")
    return fuel_used, balloon_taken


def main():
    random.seed(42)
    temps = station.temps.copy()
    active = station.active.copy()
    module = station.START_MODULE
    fuel_taken = fuel_used = balloon_taken = comm_lost = False
    running = True
    print_intro()
    print_status(module, temps, active)

    while running:
        command = input("\n> ").strip().lower()
        action = command.split(" ")[0]
        inventory = []
        if fuel_taken and not fuel_used:
            inventory.append("fuel")
        if balloon_taken:
            inventory.append("balloon")

        # Сохранение и загрузка не расходуют ход даже при обрыве связи.
        if not command:
            print("Введите команду. Список команд — help.")
        elif command == "save":
            try:
                storage.save_game(module, temps, inventory, "diesel" in active, comm_lost)
                print("Игра сохранена.")
            except OSError:
                print("Не удалось записать файл сохранения.")
        elif command == "load":
            try:
                data = storage.load_game()
            except FileNotFoundError:
                print("Сохранение не найдено.")
                continue
            except (OSError, ValueError):
                print("Не удалось прочитать сохранение. Проверьте файл.")
                continue
            module = data["module"]
            temps = data["temps"]
            comm_lost = data["comm_lost"]
            fuel_used = data["heating"]
            active = {"diesel"} if fuel_used else set()
            fuel_taken = fuel_used or "fuel" in data["inventory"]
            balloon_taken = "balloon" in data["inventory"]
            print("Игра загружена. Связь:", "потеряна" if comm_lost else "есть")
            print_status(module, temps, active)
        elif comm_lost:
            print("Обрыв связи. Ход пропущен.")
            comm_lost = False
            if "diesel" not in active:
                station.cool_down(temps, module)
            print_status(module, temps, active)
        elif command == "help":
            station.show_help()
        elif command == "look":
            look(module, temps, active, inventory)
        elif action == "go":
            module, balloon_taken, comm_lost = handle_go(
                command, module, temps, active, balloon_taken)
        elif action == "take":
            fuel_taken, balloon_taken, comm_lost = handle_take(
                command, module, temps, active, fuel_taken, balloon_taken)
        elif action == "use":
            fuel_used, balloon_taken = handle_use(
                command, module, temps, active, fuel_taken, fuel_used, balloon_taken)
        elif command == "exit":
            if module != station.WIN_MODULE:
                print("Выйти можно только из шлюза (exit).")
            elif "diesel" not in active:
                print("Без отопления вездеход не заведётся!")
            else:
                print("Вы добрались до вездехода. ПОБЕДА!")
                break
        else:
            print("Неизвестная команда. Введите help.")
        running = check_defeat(module, temps, running)


if __name__ == "__main__":
    main()
