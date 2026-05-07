import db
from datetime import datetime
from collections import defaultdict
import calendar

def get_monthly_report(year_month):
    activities = db.get_all_activities()

    # Фильтрация по месяцу
    month_activities = list(filter(
        lambda a: a['date'].startswith(year_month),
        activities
    ))

    if not month_activities:
        return None

    total_hours = sum(a['hours'] for a in month_activities)

    # Распределение по типам
    type_hours = defaultdict(float)
    for act in month_activities:
        type_hours[act['activity_type']] += act['hours']

    # Процентное распределение
    type_percent = {}
    for t, h in type_hours.items():
        type_percent[t] = round((h / total_hours) * 100)

    # Самая активная неделя
    week_hours = defaultdict(float)
    for act in month_activities:
        date_obj = datetime.strptime(act['date'], '%Y-%m-%d')
        week_num = date_obj.isocalendar()[1]
        week_hours[week_num] += act['hours']

    most_active_week = max(week_hours, key=week_hours.get) if week_hours else None

    return {
        'total_hours': total_hours,
        'type_distribution': type_percent,
        'most_active_week': most_active_week,
        'activities_count': len(month_activities)
    }

def print_monthly_report(year_month):
    report = get_monthly_report(year_month)

    if report is None:
        print(f"\nНет активностей за {year_month}")
        return

    print(f"\n{'='*50}")
    print(f"  Отчёт за {year_month}")
    print(f"{'='*50}")
    print(f"Общее количество часов: {report['total_hours']}")
    print(f"Количество активностей: {report['activities_count']}")
    print("\nРаспределение по типам:")
    for act_type, percent in report['type_distribution'].items():
        print(f"  {act_type}: {percent}%")
    if report['most_active_week']:
        print(f"\nСамая активная неделя: {report['most_active_week']}-я неделя")
    print(f"{'='*50}")

def get_yearly_social_contribution(year):
    activities = db.get_all_activities()

    year_activities = list(filter(
        lambda a: a['date'].startswith(year),
        activities
    ))

    total_hours = sum(a['hours'] for a in year_activities)
    return total_hours

def print_social_contribution(year):
    hours = get_yearly_social_contribution(year)
    print(f"\nВаш социальный вклад за {year}: {hours} часов")
    if hours > 0:
        print(f"   Это примерно {hours / 365 * 24:.1f} минут в день!")
    return hours

def generate_insights():
    """Генерирует персональные инсайты на основе всех активностей"""
    activities = db.get_all_activities()

    if not activities:
        return ["Нет активностей для анализа"]

    insights = []

    # Анализ по типам
    type_counts = defaultdict(int)
    for act in activities:
        type_counts[act['activity_type']] += 1

    total = len(activities)
    if total > 0:
        dominant_type = max(type_counts, key=type_counts.get)
        dominant_percent = round((type_counts[dominant_type] / total) * 100)
        if dominant_percent >= 50:
            insights.append(
                f"{dominant_percent}% ваших активностей связаны с "
                f"{dominant_type} — вы вдохновляете других!"
            )

    # Анализ по дням недели
    weekday_counts = defaultdict(int)
    weekday_names = ['пн', 'вт', 'ср', 'чт', 'пт', 'сб', 'вс']

    for act in activities:
        date_obj = datetime.strptime(act['date'], '%Y-%m-%d')
        weekday_counts[weekday_names[date_obj.weekday()]] += 1

    if weekday_counts:
        most_active_day = max(weekday_counts, key=weekday_counts.get)
        if most_active_day in ['сб', 'вс']:
            insights.append(
                f"Вы чаще участвуете в {most_active_day} акциях — "
                "отличная привычка!"
            )

    # Анализ продолжительности
    hours_list = [a['hours'] for a in activities]
    avg_hours = sum(hours_list) / len(hours_list)
    if avg_hours >= 4:
        insights.append(
            "Вы посвящаете много времени каждой активности — "
            "глубокий вклад!"
        )

    return insights if insights else ["Продолжайте в том же духе!"]

def check_milestones():
    activities = db.get_all_activities()
    total_hours = sum(a['hours'] for a in activities)

    milestones = [10, 25, 50, 100, 200, 500]

    # Находим последний достигнутый рубеж
    achieved = [m for m in milestones if total_hours >= m]

    if achieved:
        last_milestone = achieved[-1]
        return (f"ПОЗДРАВЛЯЕМ! Вы достигли {last_milestone} часов "
                f"гражданской активности!")

    return None

def create_milestone_notifier():
    last_checked_milestone = 0

    def check():
        nonlocal last_checked_milestone
        activities = db.get_all_activities()
        total_hours = sum(a['hours'] for a in activities)

        milestones = [10, 25, 50, 100, 200, 500]
        for m in milestones:
            if total_hours >= m and last_checked_milestone < m:
                last_checked_milestone = m
                return (f"МОТИВАЦИЯ! Вы преодолели рубеж в {m} часов! "
                        f"Ваш вклад бесценен!")
        return None

    return check

milestone_notifier = create_milestone_notifier()
