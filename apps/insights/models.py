from django.conf import settings
from django.db import models

WATER_GOAL = 8


class WaterLog(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="water_logs",
    )
    date = models.DateField()
    glasses = models.PositiveSmallIntegerField(default=0)

    class Meta:
        unique_together = ["user", "date"]
        ordering = ["-date"]

    def __str__(self):
        return f"{self.user.email} — {self.date} — {self.glasses}/{WATER_GOAL}"

    @property
    def goal_reached(self) -> bool:
        return self.glasses >= WATER_GOAL

    @property
    def percentage(self) -> int:
        return min(round((self.glasses / WATER_GOAL) * 100), 100)
