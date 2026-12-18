import os

from src.aeroplane import Aeroplane
from src.api import AeroplanesAPI
from src.services import filter_by_altitude, filter_by_country, get_top_aeroplanes
from src.storage import JSONSaver


def print_aeroplanes(aeroplanes):
    if not aeroplanes:
        print("Самолёты не найдены")
        return
    for i, aeroplane in enumerate(aeroplanes, start=1):
        print(f"{i}. {aeroplane}")


def print_menu():
    print()
    print("1 - самолёты над страной")
    print("2 - топ N самолётов по высоте")
    print("3 - самолёты по стране регистрации")
    print("4 - самолёты в диапазоне высот")
    print("5 - все сохранённые самолёты")
    print("0 - выход")


def user_interaction():
    api = AeroplanesAPI(
        username=os.getenv("OPENSKY_USERNAME"),
        password=os.getenv("OPENSKY_PASSWORD"),
    )
    saver = JSONSaver()

    while True:
        print_menu()
        try:
            command = input("Выберите пункт: ").strip()
            if command == "1":
                country = input("Введите страну (например, Spain): ").strip()
                if not country:
                    raise ValueError("Страна не введена")
                states = api.get_aeroplanes(country)
                aeroplanes = Aeroplane.cast_to_object_list(states)
                added = saver.add_aeroplanes(aeroplanes)
                print(f"Найдено самолётов: {len(aeroplanes)}")
                print(f"Сохранено новых записей: {added}")
                print_aeroplanes(aeroplanes[:10])
            elif command == "2":
                top_n = int(input("Сколько самолётов вывести: "))
                print_aeroplanes(get_top_aeroplanes(saver.get_aeroplanes(), top_n))
            elif command == "3":
                countries = input("Введите страны регистрации через запятую: ").split(",")
                print_aeroplanes(filter_by_country(saver.get_aeroplanes(), countries))
            elif command == "4":
                altitude_range = input("Введите диапазон высот (например, 3000 - 12000): ")
                print_aeroplanes(filter_by_altitude(saver.get_aeroplanes(), altitude_range))
            elif command == "5":
                print_aeroplanes(saver.get_aeroplanes())
            elif command == "0":
                break
            else:
                print("Такого пункта нет")
        except (ConnectionError, ValueError, TypeError) as error:
            print("Ошибка:", error)

    print("Программа завершена")


if __name__ == "__main__":
    user_interaction()
