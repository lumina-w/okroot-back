from django.conf import settings
from django.db import models


class ScanEntry(models.Model):
    RISK_LEVEL_CHOICES = [
        ("safe", "safe"),
        ("trace_risk", "trace_risk"),
        ("contains", "contains"),
        ("unknown", "unknown"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="scan_entries",
    )
    image = models.ImageField(upload_to="scans/")

    # Parsed from label
    product_name = models.CharField(max_length=200, blank=True)
    brand = models.CharField(max_length=100, blank=True)
    serving_size = models.CharField(max_length=50, blank=True)

    # Macros per serving
    kcal = models.IntegerField(null=True, blank=True)
    protein_g = models.FloatField(null=True, blank=True)
    carbs_g = models.FloatField(null=True, blank=True)
    fat_g = models.FloatField(null=True, blank=True)
    fiber_g = models.FloatField(null=True, blank=True)
    sugar_g = models.FloatField(null=True, blank=True)

    ingredients = models.TextField(blank=True)
    contains_gluten = models.BooleanField(null=True, blank=True)
    contains_lactose = models.BooleanField(null=True, blank=True)

    # Risk assessment
    risk_level = models.CharField(
        max_length=20,
        choices=RISK_LEVEL_CHOICES,
        null=True,
        blank=True,
    )
    cross_contamination_warning = models.BooleanField(default=False)
    triggered_conditions = models.JSONField(default=list, blank=True)
    hidden_ingredients = models.JSONField(default=list, blank=True)

    raw_response = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        label = self.product_name or f"Scan #{self.pk}"
        return f"{label} ({self.user.email})"
