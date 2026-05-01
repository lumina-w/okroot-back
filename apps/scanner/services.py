from .models import ScanEntry


def analyze_scan_image(*, user, image_base64):
    """Create a mocked scan entry until AI analysis is implemented."""
    return ScanEntry.objects.create(
        user=user,
        product_name="Test Product",
        verdict=ScanEntry.VERDICT_UNKNOWN,
        analysis_text="Pending AI analysis",
    )
