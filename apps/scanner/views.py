from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import ScanEntry
from .serializers import ScanEntryCreateSerializer, ScanEntrySerializer
from .services import analyze_scan_image


class ScanAnalyzeView(APIView):
    @extend_schema(
        request=ScanEntryCreateSerializer,
        responses={201: ScanEntrySerializer},
        summary="Analyze a food label image",
    )
    def post(self, request):
        serializer = ScanEntryCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"error": "Invalid data", "detail": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        scan_entry = analyze_scan_image(
            user=request.user,
            image_base64=serializer.validated_data["image_base64"],
        )
        return Response(
            {
                "data": ScanEntrySerializer(scan_entry).data,
                "message": "Scan analysis created.",
            },
            status=status.HTTP_201_CREATED,
        )


class ScanHistoryView(APIView):
    @extend_schema(
        responses={200: ScanEntrySerializer(many=True)},
        summary="List current user's scan history",
    )
    def get(self, request):
        scan_entries = ScanEntry.objects.filter(user=request.user).order_by(
            "-created_at"
        )
        return Response(
            {
                "data": ScanEntrySerializer(scan_entries, many=True).data,
                "message": "Scan history retrieved.",
            }
        )
