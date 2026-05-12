from django.conf import settings
from django.contrib.auth.models import (
    AbstractBaseUser,
    BaseUserManager,
    PermissionsMixin,
)
from django.db import models


class UserManager(BaseUserManager):
    def create_user(self, email, name, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email)
        user = self.model(email=email, name=name, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, name, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self.create_user(email, name, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=150)

    # Dietary conditions
    is_celiaca = models.BooleanField(default=False)
    is_diabetica = models.BooleanField(default=False)
    is_lactosa = models.BooleanField(default=False)

    FIT_GOAL_CHOICES = [
        ("none", "No specific goal"),
        ("reduce_fat", "Reduce body fat"),
        ("build_muscle", "Build muscle"),
        ("maintain", "Maintain weight"),
    ]
    fit_goal = models.CharField(max_length=20, choices=FIT_GOAL_CHOICES, default="none")

    # TDEE inputs
    weight_kg = models.FloatField(null=True, blank=True)
    height_cm = models.FloatField(null=True, blank=True)
    age = models.IntegerField(null=True, blank=True)
    ACTIVITY_CHOICES = [
        ("sedentary", "Sedentary"),
        ("light", "Light (1–3x/week)"),
        ("moderate", "Moderate (3–5x/week)"),
        ("active", "Active (6–7x/week)"),
        ("very_active", "Very active (2x/day)"),
    ]
    activity_level = models.CharField(
        max_length=20, choices=ACTIVITY_CHOICES, default="sedentary"
    )

    # Calculated
    tdee_kcal = models.IntegerField(null=True, blank=True)
    daily_calorie_target = models.IntegerField(null=True, blank=True)

    # Plan
    is_pro = models.BooleanField(default=False)

    # Preferences
    prefer_local_ingredients = models.BooleanField(default=False)

    # Metadata
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)
    onboarding_complete = models.BooleanField(default=False)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name"]
    objects = UserManager()

    def __str__(self):
        return self.email


class UserTrigger(models.Model):
    CONDITION_CELIAC = "celiac"
    CONDITION_DIABETES = "diabetes"
    CONDITION_LACTOSE = "lactose"
    CONDITION_DA = "da"

    CONDITION_CHOICES = [
        (CONDITION_CELIAC, "Celiaquía"),
        (CONDITION_DIABETES, "Diabetes"),
        (CONDITION_LACTOSE, "Intolerancia a la lactosa"),
        (CONDITION_DA, "Dermatitis atópica"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="triggers",
    )
    ingredient_name = models.CharField(max_length=200)
    condition = models.CharField(max_length=10, choices=CONDITION_CHOICES)
    confirmed = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ["user", "ingredient_name", "condition"]
        ordering = ["ingredient_name"]
        verbose_name = "User trigger"
        verbose_name_plural = "User triggers"

    def __str__(self):
        return f"{self.user.email} — {self.ingredient_name} ({self.condition})"
