from django.urls import path

from . import views

urlpatterns = [
    path("", views.RecipeListView.as_view(), name="recipe-list"),
    path("<int:pk>/", views.RecipeDetailView.as_view(), name="recipe-detail"),
    path(
        "<int:pk>/favorite/", views.RecipeFavoriteView.as_view(), name="recipe-favorite"
    ),
]
