from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Recipe
from .serializers import RecipeSerializer
from .services import get_shopping_list


def _truthy(value):
    return str(value).lower() in ("1", "true", "yes")


class RecipeListView(APIView):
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
    def get(self, request):
        return Response(
            {
                "data": get_shopping_list(request.user),
                "message": "Shopping list retrieved.",
            }
        )
