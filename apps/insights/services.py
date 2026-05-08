from datetime import timedelta
from decimal import Decimal

from django.db.models import Count
from django.utils import timezone

from apps.diary.models import DayLog, MealEntry
from apps.recipes.models import RecipeFavorite

from .models import WaterLog

ZERO = Decimal("0.0")


def get_weekly_summary(user):
    today = timezone.localdate()
    start_date = today - timedelta(days=6)

    day_logs = {
        dl.date: dl
        for dl in DayLog.objects.prefetch_related("entries__recipe").filter(
            user=user, date__range=(start_date, today)
        )
    }

    days_data = []
    for offset in range(7):
        current_date = start_date + timedelta(days=offset)
        dl = day_logs.get(current_date)
        if dl:
            days_data.append(
                {
                    "total_calories": dl.total_calories,
                    "total_protein": dl.total_protein,
                    "total_carbs": dl.total_carbs,
                    "total_fat": dl.total_fat,
                    "total_fiber": dl.total_fiber,
                    "entries_count": dl.entries.count(),
                }
            )
        else:
            days_data.append(
                {
                    "total_calories": 0,
                    "total_protein": ZERO,
                    "total_carbs": ZERO,
                    "total_fat": ZERO,
                    "total_fiber": ZERO,
                    "entries_count": 0,
                }
            )

    avg_calories = sum(d["total_calories"] for d in days_data) / 7
    avg_protein = float(sum(d["total_protein"] for d in days_data)) / 7
    avg_carbs = float(sum(d["total_carbs"] for d in days_data)) / 7
    avg_fat = float(sum(d["total_fat"] for d in days_data)) / 7
    avg_fiber = float(sum(d["total_fiber"] for d in days_data)) / 7

    calorie_target = user.daily_calorie_target or 2000
    days_on_target_calories = sum(
        1
        for d in days_data
        if d["total_calories"] >= calorie_target * 0.85
    )
    days_on_target_protein = sum(
        1 for d in days_data if float(d["total_protein"]) >= 80
    )
    days_logged = sum(1 for d in days_data if d["entries_count"] > 0)

    streak_data = get_streak(user)
    current_streak = streak_data["current_streak"]

    alerts = []
    if avg_protein < 80:
        alerts.append(
            f"Esta semana tu proteína promedio fue {round(avg_protein)}g/día. La meta es 100g."
        )
    if days_logged < 4:
        alerts.append(
            f"Solo registraste {days_logged} de 7 días esta semana. Registrar cada día "
            "te da mejor visión de tu progreso."
        )
    if avg_calories < calorie_target * 0.70:
        alerts.append(
            "Tu ingesta calórica estuvo muy por debajo de tu meta esta semana."
        )
    elif avg_calories > calorie_target * 1.20:
        alerts.append(
            "Tu ingesta calórica superó tu meta en más del 20% esta semana."
        )
    if user.is_diabetica:
        high_carb = MealEntry.objects.filter(
            day_log__user=user,
            day_log__date__range=(start_date, today),
            carbs_g__gt=50,
        ).exists()
        if high_carb:
            alerts.append(
                "Detectamos comidas con más de 50g de carbohidratos en una porción. "
                "Revisá el módulo glucémico."
            )

    return {
        "date_from": start_date,
        "date_to": today,
        "avg_calories": round(avg_calories, 1),
        "avg_protein": round(avg_protein, 1),
        "avg_carbs": round(avg_carbs, 1),
        "avg_fat": round(avg_fat, 1),
        "avg_fiber": round(avg_fiber, 1),
        "days_on_target_calories": days_on_target_calories,
        "days_on_target_protein": days_on_target_protein,
        "days_logged": days_logged,
        "current_streak": current_streak,
        "alerts": alerts,
    }


def get_streak(user):
    dates_with_entries = set(
        DayLog.objects.filter(user=user)
        .annotate(entry_count=Count("entries"))
        .filter(entry_count__gt=0)
        .values_list("date", flat=True)
    )

    if not dates_with_entries:
        return {"current_streak": 0, "longest_streak": 0, "last_logged": None}

    today = timezone.localdate()

    current_streak = 0
    check_date = today
    while check_date in dates_with_entries:
        current_streak += 1
        check_date -= timedelta(days=1)

    sorted_dates = sorted(dates_with_entries, reverse=True)

    longest_streak = 0
    run = 1
    for i in range(1, len(sorted_dates)):
        if (sorted_dates[i - 1] - sorted_dates[i]).days == 1:
            run += 1
        else:
            longest_streak = max(longest_streak, run)
            run = 1
    longest_streak = max(longest_streak, run)

    return {
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "last_logged": sorted_dates[0],
    }


def _classify_gl(gl_value):
    if gl_value < 80:
        return "low"
    elif gl_value <= 120:
        return "medium"
    return "high"


def get_glycemic_data(user):
    today = timezone.localdate()
    start_date = today - timedelta(days=6)

    day_logs = {
        dl.date: dl
        for dl in DayLog.objects.prefetch_related("entries__recipe").filter(
            user=user, date__range=(start_date, today)
        )
    }

    days = []
    total_gl = 0.0
    for offset in range(7):
        current_date = start_date + timedelta(days=offset)
        dl = day_logs.get(current_date)

        if dl and dl.entries.exists():
            gl_day = 0.0
            total_carbs = 0.0
            has_recipe_data = False
            for entry in dl.entries.all():
                carbs = float(entry.carbs_g or 0)
                if entry.recipe:
                    has_recipe_data = True
                    ig = 40 if entry.recipe.is_bajo_ig else 65
                else:
                    ig = 55
                gl_day += (ig * carbs) / 100
                total_carbs += carbs

            days.append(
                {
                    "date": current_date,
                    "estimated_gl": round(gl_day, 2),
                    "classification": _classify_gl(gl_day),
                    "total_carbs_g": round(total_carbs, 1),
                    "has_recipe_data": has_recipe_data,
                }
            )
            total_gl += gl_day
        else:
            days.append(
                {
                    "date": current_date,
                    "estimated_gl": 0.0,
                    "classification": "low",
                    "total_carbs_g": 0.0,
                    "has_recipe_data": False,
                }
            )

    weekly_avg_gl = round(total_gl / 7, 2)
    weekly_classification = _classify_gl(weekly_avg_gl)
    alert = None
    if weekly_avg_gl > 100:
        alert = (
            "Tu carga glucémica promedio esta semana fue alta. "
            "Revisá las porciones de carbohidratos."
        )

    return {
        "days": days,
        "weekly_avg_gl": weekly_avg_gl,
        "weekly_classification": weekly_classification,
        "alert": alert,
    }


def get_shopping_list(user):
    favorites = RecipeFavorite.objects.filter(user=user).select_related("recipe")
    recipes_included = []
    all_ingredients = []

    for fav in favorites:
        recipe = fav.recipe
        recipes_included.append({"id": recipe.id, "name": recipe.name})
        all_ingredients.extend(recipe.ingredients)

    deduplicated = sorted(set(all_ingredients))

    return {
        "recipes_included": recipes_included,
        "ingredients": deduplicated,
    }
