from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import (
    RecipeDetailSerializer,
    RecipeFilterSerializer,
    RecipeSerializer,
)
from .services import (
    add_favorite,
    filter_recipes,
    get_available_recipes_for_user,
    get_favorite_recipe_ids,
    remove_favorite,
)


class RecipesAPIView(APIView):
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
        serializer = RecipeSerializer(
            recipes,
            many=True,
            context={"favorite_recipe_ids": get_favorite_recipe_ids(user=request.user)},
        )
        return Response({"data": serializer.data, "message": "Recipes retrieved."})


class RecipeDetailView(RecipesAPIView):
    @extend_schema(
        responses={200: RecipeDetailSerializer},
        summary="Get recipe detail",
    )
    def get(self, request, pk):
        recipe = get_object_or_404(
            get_available_recipes_for_user(user=request.user), pk=pk
        )
        serializer = RecipeDetailSerializer(
            recipe,
            context={"favorite_recipe_ids": get_favorite_recipe_ids(user=request.user)},
        )
        return Response({"data": serializer.data, "message": "Recipe retrieved."})


class RecipeFavoriteView(RecipesAPIView):
    def get_recipe(self, request, pk):
        return get_object_or_404(
            get_available_recipes_for_user(user=request.user), pk=pk
        )

    @extend_schema(
        responses={200: RecipeDetailSerializer},
        summary="Favorite recipe",
    )
    def post(self, request, pk):
        recipe = self.get_recipe(request, pk)
        add_favorite(user=request.user, recipe=recipe)
        serializer = RecipeDetailSerializer(
            recipe,
            context={"favorite_recipe_ids": get_favorite_recipe_ids(user=request.user)},
        )
        return Response({"data": serializer.data, "message": "Recipe favorited."})

    @extend_schema(
        responses={200: None},
        summary="Remove recipe favorite",
    )
    def delete(self, request, pk):
        recipe = self.get_recipe(request, pk)
        remove_favorite(user=request.user, recipe=recipe)
        return Response({"data": None, "message": "Recipe favorite removed."})
