from django.conf import settings
from django.db import models


class DayLog(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="day_logs",
    )
    date = models.DateField()

    class Meta:
        unique_together = ("user", "date")
        ordering = ["-date"]
        verbose_name = "Day log"
        verbose_name_plural = "Day logs"

    def __str__(self):
        return f"{self.user} - {self.date}"


class MealEntry(models.Model):
    MEAL_BREAKFAST = "breakfast"
    MEAL_LUNCH = "lunch"
    MEAL_DINNER = "dinner"
    MEAL_SNACK = "snack"

    MEAL_TYPE_CHOICES = [
        (MEAL_BREAKFAST, "Breakfast"),
        (MEAL_LUNCH, "Lunch"),
        (MEAL_DINNER, "Dinner"),
        (MEAL_SNACK, "Snack"),
    ]

    day_log = models.ForeignKey(
        DayLog,
        on_delete=models.CASCADE,
        related_name="entries",
    )
    meal_type = models.CharField(max_length=20, choices=MEAL_TYPE_CHOICES)
    food_name = models.CharField(max_length=255)
    calories = models.PositiveIntegerField(null=True, blank=True)
    protein = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    carbs = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    fat = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    fiber = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Meal entry"
        verbose_name_plural = "Meal entries"

    def __str__(self):
        return f"{self.food_name} ({self.meal_type})"
