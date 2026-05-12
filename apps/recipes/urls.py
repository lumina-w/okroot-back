from django.urls import path

from . import views

urlpatterns = [
    path("", views.RecipeListView.as_view(), name="recipes-list"),
    path(
        "shopping-list/",
        views.ShoppingListView.as_view(),
        name="recipes-shopping-list",
    ),
    path(
        "from-fridge/",
        views.RecipesFromFridgeView.as_view(),
        name="recipes-from-fridge",
    ),
]
