from django.contrib.auth import authenticate
from django.db import IntegrityError
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import (  # noqa: F401 — re-exported for urls
    TokenRefreshView,
)

from .models import User, UserTrigger
from .serializers import (
    LoginSerializer,
    LogoutRequestSerializer,
    OnboardingSerializer,
    ProfileUpdateSerializer,
    RegisterSerializer,
    UserProfileSerializer,
    UserTriggerSerializer,
)
from .utils import calculate_calorie_target, calculate_tdee


def _token_response(user):
    refresh = RefreshToken.for_user(user)
    return {
        "access": str(refresh.access_token),
        "refresh": str(refresh),
        "user": UserProfileSerializer(user).data,
    }


class RegisterView(APIView):
    permission_classes = [AllowAny]
    serializer_class = RegisterSerializer

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"error": "Registration failed", "detail": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user = serializer.save()
        return Response(_token_response(user), status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [AllowAny]
    serializer_class = LoginSerializer

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"error": "Invalid request", "detail": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        email = serializer.validated_data["email"]
        password = serializer.validated_data["password"]
        user = authenticate(request, email=email, password=password)
        if not user:
            return Response(
                {
                    "error": "Invalid credentials",
                    "detail": "Email or password is incorrect.",
                },
                status=status.HTTP_401_UNAUTHORIZED,
            )
        return Response(_token_response(user))


class LogoutView(APIView):
    serializer_class = LogoutRequestSerializer

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if not refresh_token:
            return Response(
                {
                    "error": "Refresh token required",
                    "detail": "Provide 'refresh' in request body.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
        except TokenError as e:
            return Response(
                {"error": "Invalid token", "detail": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response({"data": None, "message": "Logged out successfully."})


class MeView(APIView):
    serializer_class = UserProfileSerializer

    def get(self, request):
        serializer = UserProfileSerializer(request.user)
        return Response({"data": serializer.data, "message": "User profile retrieved."})


class ProfileUpdateView(APIView):
    serializer_class = ProfileUpdateSerializer

    def patch(self, request):
        serializer = ProfileUpdateSerializer(
            request.user,
            data=request.data,
            partial=True,
            context={"request": request},
        )
        if not serializer.is_valid():
            return Response(
                {"error": "Invalid data", "detail": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user = serializer.save()
        return Response(
            {
                "data": UserProfileSerializer(user).data,
                "message": "Profile updated successfully.",
            }
        )


class OnboardingView(APIView):
    serializer_class = OnboardingSerializer

    def post(self, request):
        serializer = OnboardingSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"error": "Invalid data", "detail": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        data = serializer.validated_data
        user = request.user

        for field, value in data.items():
            setattr(user, field, value)

        user.tdee_kcal = calculate_tdee(
            user.weight_kg,
            user.height_cm,
            user.age,
            user.activity_level,
        )
        user.daily_calorie_target = calculate_calorie_target(
            user.tdee_kcal, user.fit_goal
        )
        user.onboarding_complete = True
        user.save()

        return Response(
            {
                "data": UserProfileSerializer(user).data,
                "message": "Onboarding complete.",
            }
        )


class UserTriggerListView(APIView):
    serializer_class = UserTriggerSerializer

    def get(self, request):
        qs = UserTrigger.objects.filter(user=request.user)
        return Response(
            {
                "data": UserTriggerSerializer(qs, many=True).data,
                "message": "Triggers retrieved.",
            }
        )

    def post(self, request):
        serializer = UserTriggerSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"error": "Invalid data", "detail": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            trigger = serializer.save(user=request.user)
        except IntegrityError:
            return Response(
                {
                    "error": "Duplicate trigger",
                    "detail": "You already have a trigger for this ingredient and condition.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(
            {
                "data": UserTriggerSerializer(trigger).data,
                "message": "Trigger created.",
            },
            status=status.HTTP_201_CREATED,
        )


class UserTriggerDetailView(APIView):
    serializer_class = UserTriggerSerializer

    def delete(self, request, pk):
        trigger = get_object_or_404(UserTrigger, pk=pk, user=request.user)
        trigger.delete()
        return Response({"data": None, "message": "Trigger deleted."})
