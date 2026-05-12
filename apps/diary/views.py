from datetime import datetime

from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import MealEntry
from .serializers import (
    DailySummarySerializer,
    MealEntryCreateSerializer,
    MealEntrySerializer,
    MealEntryUpdateSerializer,
    WeeklySummarySerializer,
)
from .services import get_daily_summary, get_weekly_summary


def _parse_date(value):
    try:
        return datetime.strptime(value, '%Y-%m-%d').date()
    except (TypeError, ValueError):
        return None


class MealEntryListView(APIView):
    def get(self, request):
        qs = MealEntry.objects.filter(user=request.user)
        date_str = request.query_params.get('date')
        if date_str:
            date = _parse_date(date_str)
            if date is None:
                return Response(
                    {'error': 'Invalid date', 'detail': 'Use YYYY-MM-DD.'},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            qs = qs.filter(date=date)
        meal_type = request.query_params.get('meal_type')
        if meal_type:
            qs = qs.filter(meal_type=meal_type)
        return Response({
            'data': MealEntrySerializer(qs, many=True).data,
            'message': 'Meal entries retrieved.',
        })

    def post(self, request):
        serializer = MealEntryCreateSerializer(data=request.data, context={'request': request})
        if not serializer.is_valid():
            return Response(
                {'error': 'Invalid data', 'detail': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        entry = serializer.save(user=request.user)
        return Response(
            {'data': MealEntrySerializer(entry).data, 'message': 'Meal entry created.'},
            status=status.HTTP_201_CREATED,
        )


class MealEntryDetailView(APIView):
    def _get(self, request, pk):
        return get_object_or_404(MealEntry, pk=pk, user=request.user)

    def get(self, request, pk):
        entry = self._get(request, pk)
        return Response({
            'data': MealEntrySerializer(entry).data,
            'message': 'Meal entry retrieved.',
        })

    def patch(self, request, pk):
        entry = self._get(request, pk)
        serializer = MealEntryUpdateSerializer(entry, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response(
                {'error': 'Invalid data', 'detail': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        entry = serializer.save()
        return Response({
            'data': MealEntrySerializer(entry).data,
            'message': 'Meal entry updated.',
        })

    def delete(self, request, pk):
        entry = self._get(request, pk)
        entry.delete()
        return Response({'data': None, 'message': 'Meal entry deleted.'})


class DailySummaryView(APIView):
    def get(self, request):
        date_str = request.query_params.get('date')
        if date_str:
            date = _parse_date(date_str)
            if date is None:
                return Response(
                    {'error': 'Invalid date', 'detail': 'Use YYYY-MM-DD.'},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        else:
            date = timezone.now().date()
        summary = get_daily_summary(request.user, date)
        return Response({
            'data': DailySummarySerializer(summary).data,
            'message': 'Daily summary retrieved.',
        })


class WeeklySummaryView(APIView):
    def get(self, request):
        end_str = request.query_params.get('end_date')
        end_date = _parse_date(end_str) if end_str else None
        if end_str and end_date is None:
            return Response(
                {'error': 'Invalid date', 'detail': 'Use YYYY-MM-DD.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        summary = get_weekly_summary(request.user, end_date)
        return Response({
            'data': WeeklySummarySerializer(summary).data,
            'message': 'Weekly summary retrieved.',
        })
