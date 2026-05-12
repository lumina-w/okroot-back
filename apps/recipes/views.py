from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Recipe
from .serializers import (
    FromFridgeRequestSerializer,
    FromFridgeResponseSerializer,
    RecipeSerializer,
    ShoppingListResponseSerializer,
)
from .services import find_recipes_from_fridge, get_shopping_list


def _truthy(value):
    return str(value).lower() in ("1", "true", "yes")


class RecipeListView(APIView):
    serializer_class = RecipeSerializer

    def get(self, request):
        qs = Recipe.objects.all()
        local_param = request.query_params.get("local_only")
        if local_param is not None:
            apply_filter = _truthy(local_param)
        else:
            apply_filter = bool(
                getattr(request.user, "prefer_local_ingredients", False)
            )
        if apply_filter:
            qs = qs.filter(requires_specialty_ingredients=False)
        return Response(
            {
                "data": RecipeSerializer(qs, many=True).data,
                "message": "Recipes retrieved.",
            }
        )


class ShoppingListView(APIView):
    serializer_class = ShoppingListResponseSerializer

    @extend_schema(responses={200: ShoppingListResponseSerializer})
    def get(self, request):
        return Response(
            {
                "data": get_shopping_list(request.user),
                "message": "Shopping list retrieved.",
            }
        )


class RecipesFromFridgeView(APIView):
    serializer_class = FromFridgeRequestSerializer

    @extend_schema(
        request=FromFridgeRequestSerializer,
        responses={200: FromFridgeResponseSerializer},
    )
    def post(self, request):
        serializer = FromFridgeRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"error": "Invalid data", "detail": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        local_param = request.query_params.get("local_only")
        if local_param is not None:
            local_only = _truthy(local_param)
        else:
            local_only = bool(getattr(request.user, "prefer_local_ingredients", False))
        matches = find_recipes_from_fridge(
            serializer.validated_data["ingredients"], local_only=local_only
        )
        return Response(
            {
                "data": {"recipes": matches, "match_count": len(matches)},
                "message": "Recipes matched from fridge ingredients.",
            }
        )
