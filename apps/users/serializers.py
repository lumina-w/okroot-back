from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from rest_framework.validators import UniqueTogetherValidator

from apps.payments.constants import FREE_MONTHLY_SCAN_LIMIT

from .models import User, UserTrigger
from .utils import calculate_calorie_target, calculate_tdee


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ["email", "name", "password"]

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value

    def create(self, validated_data):
        return User.objects.create_user(
            email=validated_data["email"],
            name=validated_data["name"],
            password=validated_data["password"],
        )


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()


class GoogleAuthSerializer(serializers.Serializer):
    credential = serializers.CharField(trim_whitespace=True)


class AppleAuthSerializer(serializers.Serializer):
    identity_token = serializers.CharField(trim_whitespace=True)
    nonce = serializers.CharField(trim_whitespace=True, max_length=256)
    # Apple sends the user's name only on the first authorization, to the
    # client, never inside the token.
    name = serializers.CharField(
        required=False, allow_blank=True, max_length=150, default=""
    )
    # One-time code from the native flow. The backend exchanges it for a
    # refresh token so the grant can be revoked when the account is deleted.
    authorization_code = serializers.CharField(
        required=False, allow_blank=True, max_length=2048, default=""
    )


class UserProfileSerializer(serializers.ModelSerializer):
    free_monthly_scan_limit = serializers.SerializerMethodField()
    # False for accounts created through Google/Apple until they set one; the
    # app blocks every screen behind a "create your password" step until then.
    has_password = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "name",
            "is_celiaca",
            "is_diabetica",
            "is_lactosa",
            "fit_goal",
            "weight_kg",
            "height_cm",
            "age",
            "activity_level",
            "tdee_kcal",
            "daily_calorie_target",
            "is_pro",
            "prefer_local_ingredients",
            "onboarding_complete",
            "is_email_verified",
            "date_joined",
            "free_monthly_scan_limit",
            "has_password",
        ]
        read_only_fields = [
            "id",
            "tdee_kcal",
            "daily_calorie_target",
            "date_joined",
            "is_pro",
            "is_email_verified",
        ]

    def get_free_monthly_scan_limit(self, obj) -> int:
        return FREE_MONTHLY_SCAN_LIMIT

    def get_has_password(self, obj) -> bool:
        return obj.has_usable_password()


class TokenResponseSerializer(serializers.Serializer):
    access = serializers.CharField()
    refresh = serializers.CharField()
    account_reactivated = serializers.BooleanField()
    user = UserProfileSerializer()


class UserProfileResponseSerializer(serializers.Serializer):
    data = UserProfileSerializer()
    message = serializers.CharField()


class EmptyDataResponseSerializer(serializers.Serializer):
    data = serializers.JSONField(allow_null=True)
    message = serializers.CharField()


class ErrorResponseSerializer(serializers.Serializer):
    error = serializers.CharField()
    detail = serializers.JSONField()


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class SetPasswordSerializer(serializers.Serializer):
    password = serializers.CharField(write_only=True, min_length=8)

    def validate_password(self, value):
        try:
            validate_password(value)
        except DjangoValidationError as exc:
            raise serializers.ValidationError(list(exc.messages)) from exc
        return value


class DeleteAccountSerializer(serializers.Serializer):
    password = serializers.CharField(write_only=True, max_length=128)


class AccountDeletionSerializer(serializers.Serializer):
    deletion_scheduled_for = serializers.DateTimeField()


class AccountDeletionResponseSerializer(serializers.Serializer):
    data = AccountDeletionSerializer()
    message = serializers.CharField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate_new_password(self, value):
        try:
            validate_password(value)
        except DjangoValidationError as exc:
            raise serializers.ValidationError(list(exc.messages)) from exc
        return value


class EmailConfirmationSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()


class OnboardingSerializer(serializers.Serializer):
    weight_kg = serializers.FloatField(min_value=1)
    height_cm = serializers.FloatField(min_value=1)
    age = serializers.IntegerField(min_value=1)
    activity_level = serializers.ChoiceField(
        choices=[c[0] for c in User.ACTIVITY_CHOICES]
    )
    fit_goal = serializers.ChoiceField(choices=[c[0] for c in User.FIT_GOAL_CHOICES])
    is_celiaca = serializers.BooleanField(default=False)
    is_diabetica = serializers.BooleanField(default=False)
    is_lactosa = serializers.BooleanField(default=False)


class UserTriggerSerializer(serializers.ModelSerializer):
    user = serializers.HiddenField(default=serializers.CurrentUserDefault())

    class Meta:
        model = UserTrigger
        fields = [
            "id",
            "user",
            "ingredient_name",
            "condition",
            "confirmed",
            "notes",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]
        validators = [
            UniqueTogetherValidator(
                queryset=UserTrigger.objects.all(),
                fields=["user", "ingredient_name", "condition"],
                message="Ya tenés un trigger para este ingrediente y condición.",
            )
        ]


class UserTriggerListResponseSerializer(serializers.Serializer):
    data = UserTriggerSerializer(many=True)
    message = serializers.CharField()


class UserTriggerResponseSerializer(serializers.Serializer):
    data = UserTriggerSerializer()
    message = serializers.CharField()


class ProfileUpdateSerializer(serializers.ModelSerializer):
    weight_kg = serializers.FloatField(required=False, min_value=1)
    height_cm = serializers.FloatField(required=False, min_value=1)
    age = serializers.IntegerField(required=False, min_value=1)

    class Meta:
        model = User
        fields = [
            "name",
            "weight_kg",
            "height_cm",
            "age",
            "activity_level",
            "fit_goal",
            "is_celiaca",
            "is_diabetica",
            "is_lactosa",
            "prefer_local_ingredients",
        ]

    def update(self, instance, validated_data):
        tdee_fields = {"weight_kg", "height_cm", "age", "activity_level", "fit_goal"}
        recalculate = any(field in validated_data for field in tdee_fields)

        for field, value in validated_data.items():
            setattr(instance, field, value)

        if recalculate and all([instance.weight_kg, instance.height_cm, instance.age]):
            instance.tdee_kcal = calculate_tdee(
                instance.weight_kg,
                instance.height_cm,
                instance.age,
                instance.activity_level,
            )
            instance.daily_calorie_target = calculate_calorie_target(
                instance.tdee_kcal,
                instance.fit_goal,
            )

        instance.save()
        return instance
