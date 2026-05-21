from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import RecipeFavorite
from .serializers import (
    RecipeFavoriteCreateSerializer,
    RecipeFavoriteResponseSerializer,
    RecipeFavoriteSerializer,
    RecipeFilterSerializer,
    RecipeRecommendationResponseSerializer,
    RecipeRecommendationSerializer,
    RecipeRecommendFilterSerializer,
    RecipeSerializer,
    RecipeShoppingListResponseSerializer,
)
from .services import (
    RECOMMEND_LIMIT,
    favorite_recipe_for_user,
    filter_recipes,
    get_available_recipes_for_user,
    get_favorite_recipe_ids,
    get_shopping_list_for_user,
    recommend_recipes_for_user,
)

GLYCEMIC_NOTE = (
    "Las recetas mostradas son aptas para control glucémico. "
    "Consultá con tu médico para porciones exactas."
)


class RecipeListPagination(PageNumberPagination):
    page_size = 12


class RecipesAPIView(APIView):
    def handle_exception(self, exc):
        response = super().handle_exception(exc)
        if response is not None and not (
            isinstance(response.data, dict)
            and ("error" in response.data or "data" in response.data)
        ):
            response.data = {"error": "Request failed", "detail": response.data}
        return response


class RecipeListView(RecipesAPIView):
    @extend_schema(
        parameters=[RecipeFilterSerializer],
        responses={200: RecipeSerializer(many=True)},
        summary="List available recipes",
    )
    def get(self, request):
        filter_serializer = RecipeFilterSerializer(data=request.query_params)
        if not filter_serializer.is_valid():
            return Response(
                {"error": "Invalid filters", "detail": filter_serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        recipes = get_available_recipes_for_user(user=request.user)
        recipes = filter_recipes(
            recipes=recipes,
            user=request.user,
            filters=filter_serializer.validated_data,
        )

        paginator = RecipeListPagination()
        page = paginator.paginate_queryset(recipes, request)
        serializer = RecipeSerializer(
            page,
            many=True,
            context={
                "request": request,
                "favorite_recipe_ids": get_favorite_recipe_ids(user=request.user),
            },
        )
        response = paginator.get_paginated_response(serializer.data)

        if request.user.is_diabetica and recipes.exists():
            response["X-Glycemic-Note"] = GLYCEMIC_NOTE

        return response


class RecipeRecommendView(RecipesAPIView):
    serializer_class = RecipeRecommendationSerializer

    @extend_schema(
        parameters=[RecipeRecommendFilterSerializer],
        responses={200: RecipeRecommendationResponseSerializer},
        summary="Recommend top recipes filtered by restrictions and macros",
    )
    def get(self, request):
        filter_serializer = RecipeRecommendFilterSerializer(data=request.query_params)
        if not filter_serializer.is_valid():
            return Response(
                {"error": "Invalid filters", "detail": filter_serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        filters = filter_serializer.validated_data
        recipes = recommend_recipes_for_user(
            user=request.user,
            restrictions=filters.get("restrictions"),
            macros=filters.get("macros"),
            difficulty=filters.get("difficulty"),
            meal_type=filters.get("meal_type"),
            limit=filters.get("limit", RECOMMEND_LIMIT),
        )
        serializer = RecipeRecommendationSerializer(
            recipes,
            many=True,
            context={
                "request": request,
                "favorite_recipe_ids": get_favorite_recipe_ids(user=request.user),
            },
        )
        return Response({"data": serializer.data, "message": "Top recommendations."})


class RecipeDetailView(RecipesAPIView):
    @extend_schema(
        responses={200: RecipeSerializer},
        summary="Get recipe detail",
    )
    def get(self, request, pk):
        recipe = get_object_or_404(
            get_available_recipes_for_user(user=request.user), pk=pk
        )
        serializer = RecipeSerializer(
            recipe,
            context={
                "request": request,
                "favorite_recipe_ids": get_favorite_recipe_ids(user=request.user),
            },
        )
        return Response({"data": serializer.data, "message": "Recipe retrieved."})


class RecipeFavoriteView(RecipesAPIView):
    serializer_class = RecipeFavoriteSerializer

    def _get_recipe(self, request, pk):
        return get_object_or_404(
            get_available_recipes_for_user(user=request.user), pk=pk
        )

    @extend_schema(
        request=RecipeFavoriteCreateSerializer,
        responses={
            200: RecipeFavoriteResponseSerializer,
            201: RecipeFavoriteResponseSerializer,
        },
        summary="Add recipe to favorites",
    )
    def post(self, request, pk):
        recipe = self._get_recipe(request, pk)
        in_serializer = RecipeFavoriteCreateSerializer(data=request.data or {})
        in_serializer.is_valid(raise_exception=True)
        favorite, created = favorite_recipe_for_user(
            user=request.user,
            recipe=recipe,
            idempotency_key=in_serializer.validated_data.get("idempotency_key"),
        )
        data = RecipeFavoriteSerializer(favorite).data
        if created:
            return Response(
                {"data": data, "message": "Agregado a favoritos."},
                status=status.HTTP_201_CREATED,
            )
        return Response(
            {"data": data, "message": "Ya está en favoritos."},
            status=status.HTTP_200_OK,
        )

    @extend_schema(
        responses={204: None, 404: None},
        summary="Remove recipe from favorites",
    )
    def delete(self, request, pk):
        recipe = self._get_recipe(request, pk)
        deleted, _ = RecipeFavorite.objects.filter(
            user=request.user, recipe=recipe
        ).delete()
        if not deleted:
            return Response(
                {
                    "error": "No encontrado.",
                    "detail": "Esta receta no está en tus favoritos.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


class RecipeShoppingListView(RecipesAPIView):
    serializer_class = RecipeShoppingListResponseSerializer

    @extend_schema(
        responses={200: RecipeShoppingListResponseSerializer},
        summary="Get shopping list from favorites and recent diary entries",
    )
    def get(self, request):
        data = get_shopping_list_for_user(user=request.user)
        return Response({"data": data, "message": "Shopping list generated."})
