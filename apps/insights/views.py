from drf_spectacular.utils import extend_schema
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services
from .models import WaterLog
from .serializers import (
    GlycemicErrorSerializer,
    GlycemicResponseSerializer,
    ShoppingListResponseSerializer,
    StreakResponseSerializer,
    WaterLogSerializer,
    WeeklySummaryResponseSerializer,
)


class InsightsAPIView(APIView):
    permission_classes = [IsAuthenticated]


class WeeklySummaryView(InsightsAPIView):
    serializer_class = WeeklySummaryResponseSerializer

    @extend_schema(
        responses={200: WeeklySummaryResponseSerializer},
        summary="Weekly nutrition summary for current user",
    )
    def get(self, request):
        data = services.get_weekly_summary(request.user)
        return Response(data)


class StreakView(InsightsAPIView):
    serializer_class = StreakResponseSerializer

    @extend_schema(
        responses={200: StreakResponseSerializer},
        summary="Current and longest logging streak",
    )
    def get(self, request):
        data = services.get_streak(request.user)
        return Response(data)


class GlycemicView(InsightsAPIView):
    serializer_class = GlycemicResponseSerializer

    @extend_schema(
        responses={
            200: GlycemicResponseSerializer,
            403: GlycemicErrorSerializer,
        },
        summary="Weekly glycemic load (diabetic users only)",
    )
    def get(self, request):
        if not request.user.is_diabetica:
            return Response(
                {"error": "Este módulo es exclusivo para usuarios con diabetes."},
                status=403,
            )
        data = services.get_glycemic_data(request.user)
        return Response(data)


class WaterLogView(InsightsAPIView):
    serializer_class = WaterLogSerializer

    @extend_schema(
        responses={200: WaterLogSerializer},
        summary="Get today's water log",
    )
    def get(self, request):
        from django.utils import timezone
        today = timezone.localdate()
        log, _ = WaterLog.objects.get_or_create(user=request.user, date=today)
        return Response(WaterLogSerializer(log).data)

    @extend_schema(
        request=WaterLogSerializer,
        responses={200: WaterLogSerializer, 400: WaterLogSerializer},
        summary="Update today's water log",
    )
    def patch(self, request):
        from django.utils import timezone
        today = timezone.localdate()
        log, _ = WaterLog.objects.get_or_create(user=request.user, date=today)
        serializer = WaterLogSerializer(log, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)


class ShoppingListView(InsightsAPIView):
    serializer_class = ShoppingListResponseSerializer

    @extend_schema(
        responses={200: ShoppingListResponseSerializer},
        summary="Shopping list from favorite recipes",
    )
    def get(self, request):
        data = services.get_shopping_list(request.user)
        return Response(data)
