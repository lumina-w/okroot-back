from datetime import datetime, timedelta
from decimal import Decimal

from django.shortcuts import get_object_or_404
from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import DailyHealthLog, MealEntry
from .serializers import (
    DailyHealthLogSerializer,
    DailyHealthResponseSerializer,
    DailySummaryResponseSerializer,
    DailySummarySerializer,
    MealEntryCreateSerializer,
    MealEntrySerializer,
    MealEntryUpdateSerializer,
    WeeklyHealthResponseSerializer,
    WeeklySummaryResponseSerializer,
    WeeklySummarySerializer,
)
from .services import get_daily_summary, get_weekly_summary


def _parse_date(value):
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


class MealEntryListView(APIView):
    serializer_class = MealEntrySerializer

    @extend_schema(operation_id="diary_entries_list")
    def get(self, request):
        qs = MealEntry.objects.filter(user=request.user)
        date_str = request.query_params.get("date")
        if date_str:
            date = _parse_date(date_str)
            if date is None:
                return Response(
                    {"error": "Invalid date", "detail": "Use YYYY-MM-DD."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            qs = qs.filter(date=date)
        meal_type = request.query_params.get("meal_type")
        if meal_type:
            qs = qs.filter(meal_type=meal_type)
        return Response(
            {
                "data": MealEntrySerializer(qs, many=True).data,
                "message": "Meal entries retrieved.",
            }
        )

    def post(self, request):
        serializer = MealEntryCreateSerializer(
            data=request.data, context={"request": request}
        )
        if not serializer.is_valid():
            return Response(
                {"error": "Invalid data", "detail": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        entry = serializer.save(user=request.user)
        return Response(
            {"data": MealEntrySerializer(entry).data, "message": "Meal entry created."},
            status=status.HTTP_201_CREATED,
        )


class MealEntryDetailView(APIView):
    serializer_class = MealEntrySerializer

    def _get(self, request, pk):
        return get_object_or_404(MealEntry, pk=pk, user=request.user)

    def get(self, request, pk):
        entry = self._get(request, pk)
        return Response(
            {
                "data": MealEntrySerializer(entry).data,
                "message": "Meal entry retrieved.",
            }
        )

    def patch(self, request, pk):
        entry = self._get(request, pk)
        serializer = MealEntryUpdateSerializer(entry, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response(
                {"error": "Invalid data", "detail": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        entry = serializer.save()
        return Response(
            {
                "data": MealEntrySerializer(entry).data,
                "message": "Meal entry updated.",
            }
        )

    def delete(self, request, pk):
        entry = self._get(request, pk)
        entry.delete()
        return Response({"data": None, "message": "Meal entry deleted."})


class DailySummaryView(APIView):
    serializer_class = DailySummaryResponseSerializer

    @extend_schema(responses={200: DailySummaryResponseSerializer})
    def get(self, request):
        date_str = request.query_params.get("date")
        if date_str:
            date = _parse_date(date_str)
            if date is None:
                return Response(
                    {"error": "Invalid date", "detail": "Use YYYY-MM-DD."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        else:
            date = timezone.now().date()
        summary = get_daily_summary(request.user, date)
        return Response(
            {
                "data": DailySummarySerializer(summary).data,
                "message": "Daily summary retrieved.",
            }
        )


class WeeklySummaryView(APIView):
    serializer_class = WeeklySummaryResponseSerializer

    @extend_schema(responses={200: WeeklySummaryResponseSerializer})
    def get(self, request):
        end_str = request.query_params.get("end_date")
        end_date = _parse_date(end_str) if end_str else None
        if end_str and end_date is None:
            return Response(
                {"error": "Invalid date", "detail": "Use YYYY-MM-DD."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        summary = get_weekly_summary(request.user, end_date)
        return Response(
            {
                "data": WeeklySummarySerializer(summary).data,
                "message": "Weekly summary retrieved.",
            }
        )


class DailyHealthView(APIView):
    serializer_class = DailyHealthLogSerializer

    @extend_schema(responses={200: DailyHealthResponseSerializer})
    def get(self, request):
        date_str = request.query_params.get("date")
        if date_str:
            day = _parse_date(date_str)
            if day is None:
                return Response(
                    {"error": "Invalid date", "detail": "Use YYYY-MM-DD."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        else:
            day = timezone.now().date()
        log = DailyHealthLog.objects.filter(user=request.user, date=day).first()
        data = DailyHealthLogSerializer(log).data if log else None
        return Response({"data": data, "message": "Health log retrieved."})

    def post(self, request):
        payload = dict(request.data) if hasattr(request.data, "items") else {}
        date_value = payload.pop("date", None)
        if isinstance(date_value, list):
            date_value = date_value[0] if date_value else None
        if date_value:
            day = _parse_date(date_value)
            if day is None:
                return Response(
                    {"error": "Invalid date", "detail": "Use YYYY-MM-DD."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        else:
            day = timezone.now().date()

        serializer = DailyHealthLogSerializer(data=request.data, partial=True)
        if not serializer.is_valid():
            return Response(
                {"error": "Invalid data", "detail": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        validated = {
            k: v
            for k, v in serializer.validated_data.items()
            if k in {"skin_status", "glucose_mg_dl", "energy_level", "notes"}
        }
        log, created = DailyHealthLog.objects.update_or_create(
            user=request.user,
            date=day,
            defaults=validated,
        )
        return Response(
            {
                "data": DailyHealthLogSerializer(log).data,
                "message": "Health log created." if created else "Health log updated.",
            },
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


class WeeklyHealthView(APIView):
    serializer_class = WeeklyHealthResponseSerializer

    @extend_schema(responses={200: WeeklyHealthResponseSerializer})
    def get(self, request):
        end_str = request.query_params.get("end_date")
        if end_str:
            end_date = _parse_date(end_str)
            if end_date is None:
                return Response(
                    {"error": "Invalid date", "detail": "Use YYYY-MM-DD."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        else:
            end_date = timezone.now().date()
        start_date = end_date - timedelta(days=6)

        logs_by_date = {
            log.date: log
            for log in DailyHealthLog.objects.filter(
                user=request.user,
                date__gte=start_date,
                date__lte=end_date,
            )
        }
        days = []
        for offset in range(7):
            day = start_date + timedelta(days=offset)
            log = logs_by_date.get(day)
            days.append(
                {
                    "date": day,
                    "log": DailyHealthLogSerializer(log).data if log else None,
                }
            )

        payload = {"start_date": start_date, "end_date": end_date, "days": days}
        if getattr(request.user, "is_diabetica", False):
            readings = [
                log.glucose_mg_dl
                for log in logs_by_date.values()
                if log.glucose_mg_dl is not None
            ]
            if readings:
                avg = sum(readings) / Decimal(len(readings))
                payload["glucose_avg"] = avg.quantize(Decimal("0.1"))
            else:
                payload["glucose_avg"] = None

        return Response({"data": payload, "message": "Weekly health retrieved."})
