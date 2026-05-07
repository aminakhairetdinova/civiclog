
"""
CivicLog - Журнал гражданской активности и волонтёрства
Главный модуль приложения
"""

import sys
from pathlib import Path

# Добавляем текущую директорию в PYTHONPATH
sys.path.insert(0, str(Path(__file__).parent))

import db
import activities
import analytics
import data_manager
from logger_setup import setup_logger

logger = setup_logger()

def print_menu():
    print("\n" + "=" * 50)
    print("      ГРАЖДАНСКИЙ ЖУРНАЛ АКТИВНОСТИ (CivicLog)")
    print("=" * 50)
    print("1. Добавить активность")
    print("2. Просмотреть все активности")
    print("3. Фильтровать активности")
    print("4. Редактировать активность")
    print("5. Удалить активность")
    print("-" * 30)
    print("6. Ежемесячный отчёт")
    print("7. Социальный вклад за год")
    print("8. Персональные инсайты")
    print("9. Проверить рубежи")
    print("-" * 30)
    print("10. Экспорт в CSV")
    print("11. Экспорт в ZIP (CSV + JSON + backup)")
    print("12. Импорт из ZIP")
    print("13. Создать резервную копию БД")
    print("-" * 30)
    print("0. Выход")
    print("=" * 50)

def handle_monthly_report():
    year = input("Год (YYYY): ").strip()
    month = input("Месяц (MM): ").strip()
    if len(month) == 1:
        month = '0' + month
    year_month = f"{year}-{month}"
    analytics.print_monthly_report(year_month)

def handle_social_contribution():
    year = input("Год (YYYY): ").strip()
    analytics.print_social_contribution(year)

def handle_insights():
    insights = analytics.generate_insights()
    print("\nПЕРСОНАЛЬНЫЕ ИНСАЙТЫ")
    print("-" * 40)
    for insight in insights:
        print(f"  • {insight}")
    print("-" * 40)

    # Проверяем мотивационное сообщение через замыкание
    milestone_msg = analytics.milestone_notifier()
    if milestone_msg:
        print(f"\n{milestone_msg}")

def main():
    # Инициализация
    db.init_db()
    logger.info("Приложение CivicLog запущено")

    print("\nДобро пожаловать в CivicLog!")
    print("Журнал вашей гражданской активности")

    while True:
        try:
            print_menu()
            choice = input("Ваш выбор: ").strip()

            if choice == '0':
                print("\nСпасибо, что вносите вклад в общество! До свидания!")
                logger.info("Приложение завершено")
                break

            elif choice == '1':
                activities.add_activity_interactive()
                logger.info("Добавлена новая активность")

            elif choice == '2':
                activities.list_activities()

            elif choice == '3':
                filtered = activities.filter_activities()
                if filtered is not None:
                    if filtered:
                        activities.list_activities(filtered)
                    else:
                        print("\nНет записей, соответствующих фильтру")

            elif choice == '4':
                activities.edit_activity()
                logger.info("Редактирование активности")

            elif choice == '5':
                activities.delete_activity()
                logger.info("Удаление активности")

            elif choice == '6':
                handle_monthly_report()

            elif choice == '7':
                handle_social_contribution()

            elif choice == '8':
                handle_insights()

            elif choice == '9':
                msg = analytics.check_milestones()
                if msg:
                    print(f"\n{msg}")
                else:
                    total = sum(a['hours'] for a in db.get_all_activities())
                    print(f"\nВаш общий вклад: {total} часов")
                    print("Продолжайте! Каждый час важен!")

            elif choice == '10':
                filename = input("Имя CSV файла (enter=export.csv): ").strip()
                if not filename:
                    filename = 'export.csv'
                data_manager.export_to_csv(filename)
                logger.info(f"Экспорт в CSV: {filename}")

            elif choice == '11':
                filename = input("Имя ZIP файла (enter=civiclog_export.zip): ").strip()
                if not filename:
                    filename = 'civiclog_export.zip'
                data_manager.export_to_zip(filename)
                logger.info(f"Экспорт в ZIP: {filename}")

            elif choice == '12':
                filename = input("Имя ZIP файла для импорта: ").strip()
                data_manager.import_from_zip(filename)
                logger.info(f"Импорт из ZIP: {filename}")

            elif choice == '13':
                data_manager.backup_database()
                logger.info("Создана резервная копия БД")

            else:
                print("Неверный выбор. Попробуйте снова.")

        except KeyboardInterrupt:
            print("\n\nДо свидания!")
            break
        except Exception as e:
            logger.error(f"Непредвиденная ошибка: {e}")
            print(f"\nОшибка: {e}")

if __name__ == "__main__":
    main()
