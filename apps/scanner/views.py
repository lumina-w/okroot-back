from datetime import timedelta

from django.shortcuts import get_object_or_404
from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import ScanEntry
from .serializers import ScanEntryCreateSerializer, ScanEntrySerializer
from .services import analyze_scan_image

FREE_TIER_DAILY_LIMIT = 10


class ScanHistoryPagination(PageNumberPagination):
    page_size = 10


class ScanAnalyzeView(APIView):
    @extend_schema(
        request=ScanEntryCreateSerializer,
        responses={201: ScanEntrySerializer},
        summary="Analyze a food label image",
    )
    def post(self, request):
        if not request.user.is_pro:
            window_start = timezone.now() - timedelta(hours=24)
            count = ScanEntry.objects.filter(
                user=request.user,
                created_at__gte=window_start,
            ).count()
            if count >= FREE_TIER_DAILY_LIMIT:
                return Response(
                    {
                        "error": "Límite diario alcanzado.",
                        "detail": "Podés analizar hasta 10 productos por día en el plan gratuito.",
                    },
                    status=status.HTTP_429_TOO_MANY_REQUESTS,
                )

        serializer = ScanEntryCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"error": "Invalid data", "detail": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            scan_entry = analyze_scan_image(
                user=request.user,
                image_base64=serializer.validated_data["image_base64"],
                media_type=serializer.validated_data["media_type"],
                idempotency_key=serializer.validated_data.get("idempotency_key"),
            )
        except ValueError as exc:
            return Response(
                {"error": "Imagen inválida.", "detail": str(exc)},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except Exception as exc:
            return Response(
                {"error": "Error al analizar la imagen.", "detail": str(exc)},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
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
        queryset = ScanEntry.objects.filter(user=request.user)
        paginator = ScanHistoryPagination()
        page = paginator.paginate_queryset(queryset, request)
        serializer = ScanEntrySerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)


class ScanEntryDetailView(APIView):
    serializer_class = ScanEntrySerializer

    @extend_schema(
        responses={200: ScanEntrySerializer, 403: None, 404: None},
        summary="Get a scan entry detail",
    )
    def get(self, request, pk):
        entry = get_object_or_404(ScanEntry, pk=pk)
        if entry.user != request.user:
            return Response(
                {"error": "No autorizado.", "detail": "Este registro no te pertenece."},
                status=status.HTTP_403_FORBIDDEN,
            )
        return Response(
            {
                "data": ScanEntrySerializer(entry).data,
                "message": "Scan entry retrieved.",
            }
        )

    @extend_schema(
        responses={204: None, 403: None, 404: None},
        summary="Delete a scan entry",
    )
    def delete(self, request, pk):
        entry = get_object_or_404(ScanEntry, pk=pk)
        if entry.user != request.user:
            return Response(
                {"error": "No autorizado.", "detail": "Este registro no te pertenece."},
                status=status.HTTP_403_FORBIDDEN,
            )
        entry.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
