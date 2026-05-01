from datetime import timedelta
from decimal import Decimal

from django.db.models import Count, Sum
from django.utils import timezone

from .models import DayLog, MealEntry

ZERO_DECIMAL = Decimal("0.00")


def get_day_log_for_user(*, user, date):
    return (
        DayLog.objects.prefetch_related("entries").filter(user=user, date=date).first()
    )


def get_empty_day_log_data(*, date):
    return {
        "date": date,
        "entries": [],
    }


def create_meal_entry_for_user(*, user, validated_data):
    date = validated_data.pop("date", timezone.localdate())
    day_log, _ = DayLog.objects.get_or_create(user=user, date=date)
    return MealEntry.objects.create(day_log=day_log, **validated_data)


def get_meal_entries_for_user(*, user):
    return MealEntry.objects.select_related("day_log").filter(day_log__user=user)


def get_week_summary_for_user(*, user, end_date=None):
    end_date = end_date or timezone.localdate()
    start_date = end_date - timedelta(days=6)

    rows = (
        DayLog.objects.filter(user=user, date__range=(start_date, end_date))
        .annotate(
            calories_total=Sum("entries__calories"),
            protein_total=Sum("entries__protein"),
            carbs_total=Sum("entries__carbs"),
            fat_total=Sum("entries__fat"),
            fiber_total=Sum("entries__fiber"),
            entries_count=Count("entries"),
        )
        .values(
            "date",
            "calories_total",
            "protein_total",
            "carbs_total",
            "fat_total",
            "fiber_total",
            "entries_count",
        )
    )
    totals_by_date = {row["date"]: row for row in rows}

    days = []
    for offset in range(7):
        current_date = start_date + timedelta(days=offset)
        row = totals_by_date.get(current_date, {})
        days.append(
            {
                "date": current_date,
                "calories": row.get("calories_total") or 0,
                "protein": row.get("protein_total") or ZERO_DECIMAL,
                "carbs": row.get("carbs_total") or ZERO_DECIMAL,
                "fat": row.get("fat_total") or ZERO_DECIMAL,
                "fiber": row.get("fiber_total") or ZERO_DECIMAL,
                "entries_count": row.get("entries_count") or 0,
            }
        )

    return {"days": days}
