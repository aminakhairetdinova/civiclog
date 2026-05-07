import db
from datetime import datetime

ACTIVITY_TYPES = [
    'волонтёрство',
    'благотворительность',
    'экологическая акция',
    'просветительство',
    'гражданская инициатива'
]

def validate_date(date_str):
    try:
        datetime.strptime(date_str, '%Y-%m-%d')
        return True
    except ValueError:
        return False

def validate_hours(hours_str):
    try:
        hours = float(hours_str)
        return hours > 0 and hours <= 24
    except ValueError:
        return False

def add_activity_interactive():
    print("\n--- Добавление новой активности ---")

    title = input("Название: ").strip()
    if not title:
        print("Ошибка: название не может быть пустым")
        return

    print("\nТипы активности:")
    for i, t in enumerate(ACTIVITY_TYPES, 1):
        print(f"  {i}. {t}")

    while True:
        try:
            type_choice = int(input("Выберите тип (1-5): "))
            if 1 <= type_choice <= len(ACTIVITY_TYPES):
                activity_type = ACTIVITY_TYPES[type_choice - 1]
                break
        except ValueError:
            pass
        print("Неверный выбор")

    organization = input("Организация (опционально, Enter для пропуска): ").strip()
    if not organization:
        organization = None

    while True:
        date = input("Дата (YYYY-MM-DD): ").strip()
        if validate_date(date):
            break
        print("Ошибка: неверный формат даты")

    while True:
        hours_str = input("Продолжительность (часы, 0.5-24): ").strip()
        if validate_hours(hours_str):
            hours = float(hours_str)
            break
        print("Ошибка: введите число от 0.5 до 24")

    role = input("Роль/задачи: ").strip()
    notes = input("Заметки (опционально): ").strip()
    if not notes:
        notes = None

    db.add_activity(title, activity_type, organization, date, hours, role, notes)
    print(f"\n✓ Активность \"{title}\" добавлена!")

def list_activities(activities=None):
    if activities is None:
        activities = db.get_all_activities()

    if not activities:
        print("\nНет записей об активностях")
        return

    print("\n" + "=" * 80)
    for act in activities:
        print(f"ID: {act['id']}")
        print(f"  Название: {act['title']}")
        print(f"  Тип: {act['activity_type']}")
        if act['organization']:
            print(f"  Организация: {act['organization']}")
        print(f"  Дата: {act['date']}")
        print(f"  Часы: {act['hours']}")
        if act['role']:
            print(f"  Роль: {act['role']}")
        if act['notes']:
            print(f"  Заметки: {act['notes']}")
        print("-" * 40)
    print("=" * 80)

def filter_activities():
    activities = db.get_all_activities()

    print("\n--- Фильтрация записей ---")
    print("1. По типу")
    print("2. По организации")
    print("3. По периоду (начало-конец)")
    print("4. По ключевому слову")
    print("5. Сбросить фильтр")
    print("0. Назад")

    choice = input("Выберите: ").strip()

    if choice == '0':
        return None
    elif choice == '1':
        print("\nТипы:")
        for i, t in enumerate(ACTIVITY_TYPES, 1):
            print(f"  {i}. {t}")
        try:
            tc = int(input("Выберите: "))
            if 1 <= tc <= len(ACTIVITY_TYPES):
                act_type = ACTIVITY_TYPES[tc - 1]
                filtered = list(filter(lambda a: a['activity_type'] == act_type,
                                       activities))
                return filtered
        except ValueError:
            pass
    elif choice == '2':
        orgs = set(filter(lambda o: o['organization'] is not None, activities))
        orgs = sorted({o['organization'] for o in orgs})
        for i, org in enumerate(orgs, 1):
            print(f"  {i}. {org}")
        try:
            oc = int(input("Выберите: "))
            if 1 <= oc <= len(orgs):
                filtered = list(filter(lambda a: a['organization'] == orgs[oc - 1],
                                       activities))
                return filtered
        except ValueError:
            pass
    elif choice == '3':
        start = input("Начальная дата (YYYY-MM-DD): ").strip()
        end = input("Конечная дата (YYYY-MM-DD): ").strip()
        if validate_date(start) and validate_date(end):
            filtered = list(filter(lambda a: start <= a['date'] <= end,
                                   activities))
            return filtered
    elif choice == '4':
        keyword = input("Ключевое слово: ").strip().lower()
        filtered = list(filter(
            lambda a: (keyword in a['title'].lower() or
                       (a.get('notes') and keyword in a['notes'].lower())),
            activities
        ))
        return filtered
    elif choice == '5':
        return activities

    print("Неверный выбор")
    return None

def edit_activity():
    activities = db.get_all_activities()
    if not activities:
        print("\nНет записей для редактирования")
        return

    list_activities(activities)

    try:
        act_id = int(input("\nВведите ID записи для редактирования: "))
        old = db.get_activity_by_id(act_id)
        if not old:
            print("Запись не найдена")
            return

        print(f"\nРедактирование: {old['title']}")
        print("(Enter для сохранения текущего значения)")

        title = input(f"Название [{old['title']}]: ").strip()
        title = title if title else old['title']

        print("\nТипы активности:")
        for i, t in enumerate(ACTIVITY_TYPES, 1):
            print(f"  {i}. {t}")
        print(f"Текущий: {old['activity_type']}")
        type_choice = input("Выберите новый тип (1-5) или Enter: ").strip()
        if type_choice:
            try:
                tc = int(type_choice)
                if 1 <= tc <= len(ACTIVITY_TYPES):
                    activity_type = ACTIVITY_TYPES[tc - 1]
                else:
                    activity_type = old['activity_type']
            except ValueError:
                activity_type = old['activity_type']
        else:
            activity_type = old['activity_type']

        org = input(f"Организация [{old.get('organization', '')}]: ").strip()
        organization = org if org else old.get('organization')

        date = input(f"Дата [{old['date']}]: ").strip()
        if date and validate_date(date):
            pass
        elif date:
            print("Неверный формат, оставлено текущее значение")
            date = old['date']
        else:
            date = old['date']

        hours_str = input(f"Часы [{old['hours']}]: ").strip()
        if hours_str and validate_hours(hours_str):
            hours = float(hours_str)
        elif hours_str:
            print("Неверное значение, оставлено текущее")
            hours = old['hours']
        else:
            hours = old['hours']

        role = input(f"Роль [{old.get('role', '')}]: ").strip()
        role = role if role else old.get('role')

        notes = input(f"Заметки [{old.get('notes', '')}]: ").strip()
        notes = notes if notes else old.get('notes')

        db.update_activity(act_id, title, activity_type, organization,
                           date, hours, role, notes)
        print(f"\nЗапись {act_id} обновлена!")

    except ValueError:
        print("Ошибка: неверный ID")

def delete_activity():
    activities = db.get_all_activities()
    if not activities:
        print("\nНет записей для удаления")
        return

    list_activities(activities)

    try:
        act_id = int(input("\nВведите ID записи для удаления: "))
        confirm = input(f"Удалить запись {act_id}? (y/n): ")
        if confirm.lower() == 'y':
            db.delete_activity(act_id)
            print(f"\n Запись {act_id} удалена!")
    except ValueError:
        print("Ошибка: неверный ID")
