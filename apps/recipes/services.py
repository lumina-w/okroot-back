from .models import Recipe, RecipeFavorite


def get_favorite_recipe_ids(*, user):
    return set(
        RecipeFavorite.objects.filter(user=user).values_list("recipe_id", flat=True)
    )


def get_available_recipes_for_user(*, user):
    recipes = Recipe.objects.filter(is_published=True)

    if user.is_celiaca:
        recipes = recipes.filter(is_sin_tacc=True)
    if user.is_lactosa:
        recipes = recipes.filter(is_sin_lactosa=True)
    if user.is_diabetica:
        recipes = recipes.filter(is_sin_azucar=True)

    return recipes


def filter_recipes(*, recipes, user, filters):
    if "meal_type" in filters:
        recipes = recipes.filter(meal_type=filters["meal_type"])
    if "min_protein" in filters:
        recipes = recipes.filter(protein_g__gte=filters["min_protein"])
    if "max_prep" in filters:
        recipes = recipes.filter(prep_time_min__lte=filters["max_prep"])
    if "difficulty" in filters:
        recipes = recipes.filter(difficulty=filters["difficulty"])
    if filters.get("bajo_ig") is True:
        recipes = recipes.filter(is_bajo_ig=True)
    if filters.get("favorites") is True:
        recipes = recipes.filter(favorites__user=user)

    return recipes.distinct()


def add_favorite(*, user, recipe):
    favorite, _ = RecipeFavorite.objects.get_or_create(user=user, recipe=recipe)
    return favorite


def remove_favorite(*, user, recipe):
    RecipeFavorite.objects.filter(user=user, recipe=recipe).delete()
