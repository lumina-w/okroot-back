"""Insights aggregations over MealEntry + DailyHealthLog + WaterLog.

All ranges are 7-day windows ending on today (inclusive). Glycemic load
is an *estimate* based on a default GI of 60 — not a medical figure.
Alerts are informational, not prescriptive.
"""

from collections import Counter
from datetime import timedelta

from django.utils import timezone

from apps.diary.models import DailyHealthLog, MealEntry

DEFAULT_GI = 60
PROTEIN_TARGET = 80
FIBER_TARGET = 25
SKIN_FLARE_STATUSES = ("moderate", "severe")


def _safe_sum(values):
    return sum(v for v in values if v is not None)


def _meal_macros_for_day(meals_for_day):
    return {
        "kcal": _safe_sum(m.kcal for m in meals_for_day),
        "protein_g": _safe_sum(m.protein_g for m in meals_for_day),
        "carbs_g": _safe_sum(m.carbs_g for m in meals_for_day),
        "fiber_g": _safe_sum(m.fiber_g for m in meals_for_day),
    }


def get_weekly_summary(user) -> dict:
    end_date = timezone.now().date()
    start_date = end_date - timedelta(days=6)

    meals = list(
        MealEntry.objects.filter(
            user=user,
            date__gte=start_date,
            date__lte=end_date,
        )
    )
    meals_by_date = {}
    for meal in meals:
        meals_by_date.setdefault(meal.date, []).append(meal)

    health_by_date = {}
    if user.is_diabetica:
        health_by_date = {
            log.date: log
            for log in DailyHealthLog.objects.filter(
                user=user,
                date__gte=start_date,
                date__lte=end_date,
            )
        }

    days = []
    for offset in range(7):
        d = start_date + timedelta(days=offset)
        day_meals = meals_by_date.get(d, [])
        day_data = {"date": d.isoformat(), **_meal_macros_for_day(day_meals)}
        if user.is_diabetica:
            log = health_by_date.get(d)
            day_data["skin_status"] = log.skin_status if log else None
            day_data["glucose_mg_dl"] = (
                float(log.glucose_mg_dl)
                if log and log.glucose_mg_dl is not None
                else None
            )
        days.append(day_data)

    avg_kcal = sum(d["kcal"] for d in days) / 7
    avg_protein = sum(d["protein_g"] for d in days) / 7
    avg_carbs = sum(d["carbs_g"] for d in days) / 7
    avg_fiber = sum(d["fiber_g"] for d in days) / 7

    alerts = []
    if avg_protein < PROTEIN_TARGET:
        alerts.append(
            {
                "type": "protein_low",
                "message": f"Promedio proteína bajo: {avg_protein:.0f}g (meta {PROTEIN_TARGET}g+)",
                "severity": "warning",
            }
        )
    if avg_fiber < FIBER_TARGET:
        alerts.append(
            {
                "type": "fiber_low",
                "message": f"Promedio fibra bajo: {avg_fiber:.0f}g (meta {FIBER_TARGET}g+)",
                "severity": "warning",
            }
        )

    if user.is_diabetica:
        flare_dates = [
            d
            for d, log in health_by_date.items()
            if log.skin_status in SKIN_FLARE_STATUSES
        ]
        if len(flare_dates) >= 2:
            flare_meals = [m for m in meals if m.date in flare_dates]
            counts = Counter(m.name.strip().lower() for m in flare_meals if m.name)
            top = counts.most_common(3)
            if top:
                alerts.append(
                    {
                        "type": "skin_correlation",
                        "message": (
                            f"Detectado: días con inflamación coinciden con {top[0][0]}"
                        ),
                        "severity": "info",
                        "top_foods": [name for name, _ in top],
                    }
                )

    return {
        "period": f"{start_date.isoformat()} a {end_date.isoformat()}",
        "days": days,
        "summary": {
            "avg_kcal": round(avg_kcal),
            "avg_protein_g": round(avg_protein, 1),
            "avg_carbs_g": round(avg_carbs, 1),
            "avg_fiber_g": round(avg_fiber, 1),
        },
        "alerts": alerts,
    }


def get_streak(user) -> dict:
    """Días consecutivos hacia atrás (incluyendo hoy) con al menos una MealEntry."""
    today = timezone.now().date()
    streak = 0
    current = today
    while MealEntry.objects.filter(user=user, date=current).exists():
        streak += 1
        current -= timedelta(days=1)

    return {
        "current_streak": streak,
        "last_entry_date": (
            (today - timedelta(days=streak)).isoformat() if streak > 0 else None
        ),
        "message": (
            f"{streak} días consecutivos registrando comidas"
            if streak > 0
            else "Sin registro aún"
        ),
    }


def get_glycemic_data(user) -> dict | None:
    """Glycemic load estimate for diabetic users only.

    GL estimate = (total_carbs_g * GI_avg) / 100 with GI_avg=60 default.
    Not a medical figure.
    """
    if not user.is_diabetica:
        return None

    end_date = timezone.now().date()
    start_date = end_date - timedelta(days=6)

    meals_by_date = {}
    for meal in MealEntry.objects.filter(
        user=user,
        date__gte=start_date,
        date__lte=end_date,
    ):
        meals_by_date.setdefault(meal.date, []).append(meal)

    health_by_date = {
        log.date: log
        for log in DailyHealthLog.objects.filter(
            user=user,
            date__gte=start_date,
            date__lte=end_date,
        )
    }

    days = []
    for offset in range(7):
        d = start_date + timedelta(days=offset)
        day_meals = meals_by_date.get(d, [])
        total_carbs = _safe_sum(m.carbs_g for m in day_meals)
        estimated_gl = (total_carbs * DEFAULT_GI) / 100
        log = health_by_date.get(d)
        glucose = (
            float(log.glucose_mg_dl) if log and log.glucose_mg_dl is not None else None
        )
        days.append(
            {
                "date": d.isoformat(),
                "carbs_g": total_carbs,
                "estimated_gl": round(estimated_gl, 1),
                "glucose_mg_dl": glucose,
            }
        )

    avg_gl = sum(d["estimated_gl"] for d in days) / 7
    glucose_readings = [
        d["glucose_mg_dl"] for d in days if d["glucose_mg_dl"] is not None
    ]
    avg_glucose = (
        round(sum(glucose_readings) / len(glucose_readings), 1)
        if glucose_readings
        else None
    )

    return {
        "period": f"{start_date.isoformat()} a {end_date.isoformat()}",
        "days": days,
        "weekly_avg_gl": round(avg_gl, 1),
        "weekly_avg_glucose_mg_dl": avg_glucose,
        "targets": {
            "daily_gl_low": "<80",
            "daily_gl_medium": "80-120",
            "daily_gl_high": ">120",
        },
    }
