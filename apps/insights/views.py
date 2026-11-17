from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services
from .models import WaterLog
from .serializers import (
    GlycemicEnvelopeSerializer,
    GlycemicErrorSerializer,
    GlycemicResponseSerializer,
    ShoppingListEnvelopeSerializer,
    ShoppingListResponseSerializer,
    StreakEnvelopeSerializer,
    StreakResponseSerializer,
    WaterLogResponseSerializer,
    WaterLogSerializer,
    WeeklySummaryEnvelopeSerializer,
    WeeklySummaryResponseSerializer,
)


class InsightsAPIView(APIView):
    permission_classes = [IsAuthenticated]


class WeeklySummaryView(InsightsAPIView):
    serializer_class = WeeklySummaryResponseSerializer

    @extend_schema(
        responses={200: WeeklySummaryEnvelopeSerializer},
        summary="Weekly nutrition summary for current user",
    )
    def get(self, request):
        data = services.get_weekly_summary(request.user)
        return Response({"data": data, "message": "Weekly summary retrieved."})


class StreakView(InsightsAPIView):
    serializer_class = StreakResponseSerializer

    @extend_schema(
        responses={200: StreakEnvelopeSerializer},
        summary="Current and longest logging streak",
    )
    def get(self, request):
        data = services.get_streak(request.user)
        return Response({"data": data, "message": "Streak retrieved."})


class GlycemicView(InsightsAPIView):
    serializer_class = GlycemicResponseSerializer

    @extend_schema(
        responses={
            200: GlycemicEnvelopeSerializer,
            403: GlycemicErrorSerializer,
        },
        summary="Weekly glycemic load (diabetic users only)",
    )
    def get(self, request):
        if not request.user.is_diabetica:
            return Response(
                {
                    "error": "No autorizado.",
                    "detail": "Este módulo es exclusivo para usuarios con diabetes.",
                },
                status=status.HTTP_403_FORBIDDEN,
            )
        data = services.get_glycemic_data(request.user)
        return Response({"data": data, "message": "Glycemic data retrieved."})


class WaterLogView(InsightsAPIView):
    serializer_class = WaterLogSerializer

    @extend_schema(
        responses={200: WaterLogResponseSerializer},
        summary="Get today's water log",
    )
    def get(self, request):
        today = timezone.localdate()
        log, _ = WaterLog.objects.get_or_create(user=request.user, date=today)
        return Response(
            {"data": WaterLogSerializer(log).data, "message": "Water log retrieved."}
        )

    @extend_schema(
        request=WaterLogSerializer,
        responses={200: WaterLogResponseSerializer, 400: None},
        summary="Update today's water log",
    )
    def patch(self, request):
        today = timezone.localdate()
        log, _ = WaterLog.objects.get_or_create(user=request.user, date=today)
        serializer = WaterLogSerializer(log, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response(
                {"error": "Invalid data", "detail": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer.save()
        return Response({"data": serializer.data, "message": "Water log updated."})


class ShoppingListView(InsightsAPIView):
    serializer_class = ShoppingListResponseSerializer

    @extend_schema(
        responses={200: ShoppingListEnvelopeSerializer},
        summary="Shopping list from favorite recipes",
    )
    def get(self, request):
        data = services.get_shopping_list(request.user)
        return Response({"data": data, "message": "Shopping list retrieved."})
