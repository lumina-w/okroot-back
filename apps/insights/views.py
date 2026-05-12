from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import WaterLog
from .serializers import WaterLogSerializer
from .services import get_glycemic_data, get_streak, get_weekly_summary


class WeeklySummaryView(APIView):
    def get(self, request):
        return Response(
            {
                "data": get_weekly_summary(request.user),
                "message": "Weekly summary retrieved.",
            }
        )


class StreakView(APIView):
    def get(self, request):
        return Response(
            {
                "data": get_streak(request.user),
                "message": "Streak retrieved.",
            }
        )


class GlycemicView(APIView):
    def get(self, request):
        if not request.user.is_diabetica:
            return Response(
                {
                    "error": "Diabetic users only",
                    "detail": "Módulo exclusivo para usuarios con diabetes.",
                },
                status=status.HTTP_403_FORBIDDEN,
            )
        return Response(
            {
                "data": get_glycemic_data(request.user),
                "message": "Glycemic data retrieved.",
            }
        )


class WaterLogView(APIView):
    serializer_class = WaterLogSerializer

    def get(self, request):
        today = timezone.now().date()
        log, _ = WaterLog.objects.get_or_create(user=request.user, date=today)
        return Response(
            {
                "data": WaterLogSerializer(log).data,
                "message": "Water log retrieved.",
            }
        )

    def patch(self, request):
        today = timezone.now().date()
        log, _ = WaterLog.objects.get_or_create(user=request.user, date=today)
        serializer = WaterLogSerializer(log, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response(
                {"error": "Invalid data", "detail": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer.save()
        return Response(
            {
                "data": serializer.data,
                "message": "Water log updated.",
            }
        )
