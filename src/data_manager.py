import csv
import json
import zipfile
import sqlite3
import shutil
from pathlib import Path
from datetime import datetime
import config
import db

def export_to_csv(filename='export.csv'):
    activities = db.get_all_activities()

    if not activities:
        print("Нет данных для экспорта")
        return False

    with open(filename, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['date', 'type', 'organization', 'hours', 'role'])

        for act in activities:
            writer.writerow([
                act['date'],
                act['activity_type'],
                act.get('organization', ''),
                act['hours'],
                act.get('role', '')
            ])

    print(f"Экспортировано в {filename}")
    return True

def export_to_json(filename='export_full.json'):
    activities = db.get_all_activities()

    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(activities, f, ensure_ascii=False, indent=2)

    print(f"Экспортировано в {filename}")
    return True

def backup_database():
    backup_dir = Path('backups')
    backup_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_filename = backup_dir / f'backup_{timestamp}.sqlite'

    db_path = config.get_db_path()
    shutil.copy2(db_path, backup_filename)

    print(f"Резервная копия создана: {backup_filename}")
    return backup_filename

def export_to_zip(zip_filename='civiclog_export.zip'):
    # Сначала создаём временные файлы
    csv_file = 'temp_export.csv'
    json_file = 'temp_export.json'
    backup_file = backup_database()

    export_to_csv(csv_file)
    export_to_json(json_file)

    # Создаём ZIP-архив
    with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        zipf.write(csv_file)
        zipf.write(json_file)
        zipf.write(backup_file, arcname=Path(backup_file).name)

    # Удаляем временные файлы
    Path(csv_file).unlink()
    Path(json_file).unlink()

    print(f"Архив создан: {zip_filename}")
    return True

def import_from_zip(zip_filename):
    if not Path(zip_filename).exists():
        print(f"Файл {zip_filename} не найден")
        return False

    extract_dir = Path('temp_import')
    extract_dir.mkdir(exist_ok=True)

    try:
        with zipfile.ZipFile(zip_filename, 'r') as zipf:
            zipf.extractall(extract_dir)

        # Ищем JSON файл с полными записями
        json_files = list(extract_dir.glob('*.json'))
        if not json_files:
            print("JSON файл не найден в архиве")
            return False

        with open(json_files[0], 'r', encoding='utf-8') as f:
            activities = json.load(f)

        # Импортируем записи в БД
        for act in activities:
            db.add_activity(
                act['title'],
                act['activity_type'],
                act.get('organization'),
                act['date'],
                act['hours'],
                act.get('role', ''),
                act.get('notes')
            )

        print(f"Импортировано {len(activities)} записей из {zip_filename}")

        # Очистка
        shutil.rmtree(extract_dir)
        return True

    except Exception as e:
        print(f"Ошибка импорта: {e}")
        return False
