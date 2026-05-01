from django.conf import settings
from django.db import models


class ScanEntry(models.Model):
    VERDICT_OK = "ok"
    VERDICT_CAUTION = "caution"
    VERDICT_NO = "no"
    VERDICT_UNKNOWN = "unknown"

    VERDICT_CHOICES = [
        (VERDICT_OK, "OK"),
        (VERDICT_CAUTION, "Caution"),
        (VERDICT_NO, "No"),
        (VERDICT_UNKNOWN, "Unknown"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="scan_entries",
    )
    product_name = models.CharField(max_length=255)
    verdict = models.CharField(
        max_length=20,
        choices=VERDICT_CHOICES,
        default=VERDICT_UNKNOWN,
    )
    analysis_text = models.TextField()
    thumbnail_url = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Scan entry"
        verbose_name_plural = "Scan entries"

    def __str__(self):
        return f"{self.product_name} ({self.verdict})"
