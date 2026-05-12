from datetime import timedelta

from django.db.models import Sum
from django.utils import timezone

from .models import MealEntry

MACRO_FIELDS = ("kcal", "protein_g", "carbs_g", "fat_g", "fiber_g", "sugar_g")


def _aggregate(qs):
    aggregates = {f"{f}__sum": Sum(f) for f in MACRO_FIELDS}
    result = qs.aggregate(**aggregates)
    return {f: (result[f"{f}__sum"] or 0) for f in MACRO_FIELDS}


def get_daily_summary(user, date) -> dict:
    """Aggregate macros for a user's MealEntries on a given date."""
    qs = MealEntry.objects.filter(user=user, date=date)
    totals = _aggregate(qs)
    by_meal_type = {}
    for entry in qs:
        by_meal_type.setdefault(entry.meal_type, []).append(
            {
                "id": entry.id,
                "name": entry.name,
                **{f: getattr(entry, f) for f in MACRO_FIELDS},
            }
        )
    return {
        "date": date,
        "totals": totals,
        "daily_calorie_target": user.daily_calorie_target,
        "by_meal_type": by_meal_type,
    }


def get_weekly_summary(user, end_date=None) -> dict:
    """Aggregate macros for the 7 days ending on `end_date` (default: today)."""
    if end_date is None:
        end_date = timezone.now().date()
    start_date = end_date - timedelta(days=6)
    qs = MealEntry.objects.filter(user=user, date__gte=start_date, date__lte=end_date)
    totals = _aggregate(qs)

    days = []
    for offset in range(7):
        day = start_date + timedelta(days=offset)
        day_qs = qs.filter(date=day)
        days.append({"date": day, "totals": _aggregate(day_qs)})

    return {
        "start_date": start_date,
        "end_date": end_date,
        "totals": totals,
        "daily_calorie_target": user.daily_calorie_target,
        "days": days,
    }
