from django.conf import settings
from django.db import models
from django.db.models import Sum


class DayLog(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="day_logs",
    )
    date = models.DateField()

    class Meta:
        unique_together = ["user", "date"]
        ordering = ["-date"]
        verbose_name = "Day log"
        verbose_name_plural = "Day logs"

    def __str__(self):
        return f"{self.user.email} — {self.date}"

    @property
    def total_calories(self):
        return self.entries.aggregate(total=Sum("estimated_calories"))["total"] or 0

    @property
    def total_protein(self):
        return self.entries.aggregate(total=Sum("protein_g"))["total"] or 0

    @property
    def total_carbs(self):
        return self.entries.aggregate(total=Sum("carbs_g"))["total"] or 0

    @property
    def total_fat(self):
        return self.entries.aggregate(total=Sum("fat_g"))["total"] or 0

    @property
    def total_fiber(self):
        return self.entries.aggregate(total=Sum("fiber_g"))["total"] or 0


class MealEntry(models.Model):
    MEAL_BREAKFAST = "breakfast"
    MEAL_LUNCH = "lunch"
    MEAL_DINNER = "dinner"
    MEAL_SNACK = "snack"

    MEAL_TYPES = [
        (MEAL_BREAKFAST, "Desayuno"),
        (MEAL_LUNCH, "Almuerzo"),
        (MEAL_DINNER, "Cena"),
        (MEAL_SNACK, "Snack"),
    ]

    day_log = models.ForeignKey(
        DayLog,
        on_delete=models.CASCADE,
        related_name="entries",
    )
    meal_type = models.CharField(max_length=10, choices=MEAL_TYPES)
    food_name = models.CharField(max_length=255)
    estimated_calories = models.PositiveIntegerField(null=True, blank=True)
    protein_g = models.DecimalField(max_digits=6, decimal_places=1, null=True, blank=True)
    carbs_g = models.DecimalField(max_digits=6, decimal_places=1, null=True, blank=True)
    fat_g = models.DecimalField(max_digits=6, decimal_places=1, null=True, blank=True)
    fiber_g = models.DecimalField(max_digits=6, decimal_places=1, null=True, blank=True)
    recipe = models.ForeignKey(
        "recipes.Recipe",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="meal_entries",
    )
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["meal_type"]
        verbose_name = "Meal entry"
        verbose_name_plural = "Meal entries"

    def __str__(self):
        return f"{self.day_log.date} — {self.meal_type}: {self.food_name}"
