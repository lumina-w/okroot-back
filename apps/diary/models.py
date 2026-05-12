from django.conf import settings
from django.db import models


class MealEntry(models.Model):
    MEAL_TYPE_CHOICES = [
        ('breakfast', 'Breakfast'),
        ('lunch', 'Lunch'),
        ('dinner', 'Dinner'),
        ('snack', 'Snack'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='meal_entries',
    )
    scan_entry = models.ForeignKey(
        'scanner.ScanEntry',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='meal_entries',
    )

    name = models.CharField(max_length=200)
    meal_type = models.CharField(max_length=20, choices=MEAL_TYPE_CHOICES)
    date = models.DateField()

    kcal = models.IntegerField(null=True, blank=True)
    protein_g = models.FloatField(null=True, blank=True)
    carbs_g = models.FloatField(null=True, blank=True)
    fat_g = models.FloatField(null=True, blank=True)
    fiber_g = models.FloatField(null=True, blank=True)
    sugar_g = models.FloatField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', 'meal_type', '-created_at']
        indexes = [models.Index(fields=['user', 'date'])]

    def __str__(self):
        return f'{self.name} ({self.meal_type}, {self.date})'
