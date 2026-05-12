from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import ScanEntry
from .serializers import ScanCreateSerializer, ScanEntrySerializer
from .services import ScannerServiceError, scan_label


class ScanView(APIView):
    parser_classes = [MultiPartParser, FormParser]
    serializer_class = ScanEntrySerializer

    def post(self, request):
        serializer = ScanCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"error": "Invalid data", "detail": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        image = serializer.validated_data["image"]
        try:
            parsed = scan_label(image, request.user)
        except ScannerServiceError as exc:
            return Response(
                {"error": "Scanner failed", "detail": str(exc)},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        raw_response = parsed.pop("raw_response", {})
        list_defaults = {"triggered_conditions", "hidden_ingredients"}
        cleaned = {}
        for k, v in parsed.items():
            if k in list_defaults:
                cleaned[k] = v if v is not None else []
            elif k == "cross_contamination_warning":
                cleaned[k] = bool(v) if v is not None else False
            elif v is not None:
                cleaned[k] = v
        scan = ScanEntry.objects.create(
            user=request.user,
            image=image,
            raw_response=raw_response,
            **cleaned,
        )
        return Response(
            {
                "data": ScanEntrySerializer(scan).data,
                "message": "Scan parsed successfully.",
            },
            status=status.HTTP_201_CREATED,
        )


class ScanHistoryView(APIView):
    serializer_class = ScanEntrySerializer

    def get(self, request):
        qs = ScanEntry.objects.filter(user=request.user)
        limit = request.query_params.get("limit")
        if limit and limit.isdigit():
            qs = qs[: int(limit)]
        return Response(
            {
                "data": ScanEntrySerializer(qs, many=True).data,
                "message": "Scan history retrieved.",
            }
        )


class ScanDetailView(APIView):
    serializer_class = ScanEntrySerializer

    def get(self, request, pk):
        scan = get_object_or_404(ScanEntry, pk=pk, user=request.user)
        return Response(
            {
                "data": ScanEntrySerializer(scan).data,
                "message": "Scan retrieved.",
            }
        )

    def delete(self, request, pk):
        scan = get_object_or_404(ScanEntry, pk=pk, user=request.user)
        scan.delete()
        return Response({"data": None, "message": "Scan deleted."})
