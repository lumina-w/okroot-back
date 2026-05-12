from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services
from .models import WaterLog
from .serializers import WaterLogSerializer


class InsightsAPIView(APIView):
    permission_classes = [IsAuthenticated]


class WeeklySummaryView(InsightsAPIView):
    def get(self, request):
        data = services.get_weekly_summary(request.user)
        return Response(data)


class StreakView(InsightsAPIView):
    def get(self, request):
        data = services.get_streak(request.user)
        return Response(data)


class GlycemicView(InsightsAPIView):
    def get(self, request):
        if not request.user.is_diabetica:
            return Response(
                {"error": "Este módulo es exclusivo para usuarios con diabetes."},
                status=403,
            )
        data = services.get_glycemic_data(request.user)
        return Response(data)


class WaterLogView(InsightsAPIView):
    def get(self, request):
        from django.utils import timezone
        today = timezone.localdate()
        log, _ = WaterLog.objects.get_or_create(user=request.user, date=today)
        return Response(WaterLogSerializer(log).data)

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
    def get(self, request):
        data = services.get_shopping_list(request.user)
        return Response(data)
