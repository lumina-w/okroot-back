from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import (
    DayLogSerializer,
    EmptyDayLogSerializer,
    MealEntrySerializer,
    MealEntryWriteSerializer,
    WeekSummarySerializer,
    get_requested_date,
)
from .services import (
    create_meal_entry_for_user,
    get_day_log_for_user,
    get_empty_day_log_data,
    get_meal_entries_for_user,
    get_week_summary_for_user,
)


class DiaryAPIView(APIView):
    def handle_exception(self, exc):
        response = super().handle_exception(exc)
        if response is not None and not (
            isinstance(response.data, dict)
            and ("error" in response.data or "data" in response.data)
        ):
            response.data = {
                "error": "Request failed",
                "detail": response.data,
            }
        return response


class DayLogView(DiaryAPIView):
    @extend_schema(
        responses={200: DayLogSerializer},
        summary="Get day log for a date",
    )
    def get(self, request):
        date = get_requested_date(request)
        day_log = get_day_log_for_user(user=request.user, date=date)
        if day_log is None:
            data = EmptyDayLogSerializer(get_empty_day_log_data(date=date)).data
        else:
            data = DayLogSerializer(day_log).data

        return Response({"data": data, "message": "Day log retrieved."})


class MealEntryCreateView(DiaryAPIView):
    @extend_schema(
        request=MealEntryWriteSerializer,
        responses={201: MealEntrySerializer},
        summary="Create diary meal entry",
    )
    def post(self, request):
        serializer = MealEntryWriteSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"error": "Invalid data", "detail": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        meal_entry = create_meal_entry_for_user(
            user=request.user,
            validated_data=serializer.validated_data,
        )
        return Response(
            {
                "data": MealEntrySerializer(meal_entry).data,
                "message": "Meal entry created.",
            },
            status=status.HTTP_201_CREATED,
        )


class MealEntryDetailView(DiaryAPIView):
    def get_object(self, request, pk):
        return get_object_or_404(get_meal_entries_for_user(user=request.user), pk=pk)

    @extend_schema(
        responses={200: MealEntrySerializer},
        summary="Get diary meal entry",
    )
    def get(self, request, pk):
        meal_entry = self.get_object(request, pk)
        return Response(
            {
                "data": MealEntrySerializer(meal_entry).data,
                "message": "Meal entry retrieved.",
            }
        )

    @extend_schema(
        request=MealEntryWriteSerializer,
        responses={200: MealEntrySerializer},
        summary="Update diary meal entry",
    )
    def patch(self, request, pk):
        meal_entry = self.get_object(request, pk)
        serializer = MealEntryWriteSerializer(
            meal_entry,
            data=request.data,
            partial=True,
        )
        if not serializer.is_valid():
            return Response(
                {"error": "Invalid data", "detail": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer.save()
        return Response(
            {
                "data": MealEntrySerializer(meal_entry).data,
                "message": "Meal entry updated.",
            }
        )

    @extend_schema(
        responses={200: None},
        summary="Delete diary meal entry",
    )
    def delete(self, request, pk):
        meal_entry = self.get_object(request, pk)
        meal_entry.delete()
        return Response(
            {"data": None, "message": "Meal entry deleted."},
            status=status.HTTP_200_OK,
        )


class WeekSummaryView(DiaryAPIView):
    @extend_schema(
        responses={200: WeekSummarySerializer},
        summary="Get last 7 days diary summary",
    )
    def get(self, request):
        data = WeekSummarySerializer(get_week_summary_for_user(user=request.user)).data
        return Response({"data": data, "message": "Week summary retrieved."})
