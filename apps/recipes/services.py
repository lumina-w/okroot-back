from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from .models import Recipe, RecipeFavorite

_CATEGORY_MAP = {
    "proteínas": [
        "pollo",
        "huevo",
        "clara",
        "atún",
        "salmón",
        "trucha",
        "pavo",
        "res",
        "cerdo",
        "tofu",
        "carne",
        "filete",
        "pechuga",
        "lomo",
        "bife",
        "mero",
        "calamar",
        "langostino",
        "sardina",
    ],
    "verduras": [
        "espinaca",
        "brócoli",
        "zanahoria",
        "tomate",
        "cebolla",
        "ajo",
        "calabacín",
        "zucchini",
        "col",
        "coliflor",
        "champiñón",
        "espárrago",
        "choclo",
        "boniato",
        "pimiento",
        "pepino",
        "lechuga",
        "rúcula",
        "apio",
        "remolacha",
    ],
    "carbohidratos": [
        "quinua",
        "quinoa",
        "arroz",
        "batata",
        "camote",
        "papa",
        "avena",
        "lenteja",
        "pan",
        "pasta",
        "harina",
        "garbanzo",
        "poroto",
        "chaucha",
    ],
    "grasas": [
        "aguacate",
        "palta",
        "aceite",
        "ghee",
        "almendra",
        "nuez",
        "mantequilla",
        "manteca",
        "tahini",
        "maní",
        "semilla",
    ],
}
_CATEGORY_ORDER = ["proteínas", "verduras", "carbohidratos", "grasas", "otros"]


def _categorize(ingredient: str) -> str:
    lower = ingredient.lower()
    for category, keywords in _CATEGORY_MAP.items():
        if any(kw in lower for kw in keywords):
            return category
    return "otros"


def get_shopping_list_for_user(*, user) -> dict:
    from apps.diary.models import MealEntry

    # 1. Ingredients from favorites
    favorites = list(RecipeFavorite.objects.filter(user=user).select_related("recipe"))
    raw = []
    for fav in favorites:
        raw.extend(fav.recipe.ingredients or [])

    # 2. Ingredients from diary entries in the last 7 days that reference a recipe
    start_date = timezone.localdate() - timedelta(days=6)
    favorite_recipe_ids = {fav.recipe_id for fav in favorites}
    diary_recipe_ids = (
        set(
            MealEntry.objects.filter(
                day_log__user=user,
                day_log__date__gte=start_date,
                recipe__isnull=False,
            ).values_list("recipe_id", flat=True)
        )
        - favorite_recipe_ids
    )
    for recipe in Recipe.objects.filter(pk__in=diary_recipe_ids):
        raw.extend(recipe.ingredients or [])

    # 3. Deduplicate (case-insensitive, strip; preserve first-seen casing)
    seen: set[str] = set()
    deduped: list[str] = []
    for ing in raw:
        key = ing.strip().lower()
        if key not in seen:
            seen.add(key)
            deduped.append(ing.strip())

    # 4. Categorize
    categories: dict[str, list[str]] = {cat: [] for cat in _CATEGORY_ORDER}
    for ing in deduped:
        categories[_categorize(ing)].append(ing)

    return {
        "generated_at": timezone.now().isoformat(),
        "total_items": len(deduped),
        "categories": categories,
    }


def get_favorite_recipe_ids(*, user):
    return set(
        RecipeFavorite.objects.filter(user=user).values_list("recipe_id", flat=True)
    )


def favorite_recipe_for_user(*, user, recipe, idempotency_key=None):
    """
    Mark a recipe as favorite. Idempotent on (user, idempotency_key) or
    (user, recipe). Returns (favorite, created).
    """
    if idempotency_key is not None:
        existing = RecipeFavorite.objects.filter(
            user=user, idempotency_key=idempotency_key
        ).first()
        if existing is not None:
            return existing, False

    with transaction.atomic():
        favorite, created = RecipeFavorite.objects.get_or_create(
            user=user,
            recipe=recipe,
            defaults={
                "idempotency_key": idempotency_key,
                "synced_at": timezone.now() if idempotency_key is not None else None,
            },
        )
        if (
            not created
            and idempotency_key is not None
            and favorite.idempotency_key is None
        ):
            favorite.idempotency_key = idempotency_key
            favorite.synced_at = timezone.now()
            favorite.save(update_fields=["idempotency_key", "synced_at"])

    return favorite, created


def get_available_recipes_for_user(*, user):
    recipes = Recipe.objects.filter(is_published=True)

    if user.is_celiaca:
        recipes = recipes.filter(is_sin_tacc=True)
    if user.is_lactosa:
        recipes = recipes.filter(is_sin_lactosa=True)
    if user.is_diabetica:
        recipes = recipes.filter(is_sin_azucar=True)
    if user.prefer_local_ingredients:
        recipes = recipes.filter(requires_specialty_ingredients=False)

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
        recipes = recipes.filter(favorited_by__user=user)
    if filters.get("local_only") is True:
        recipes = recipes.filter(requires_specialty_ingredients=False)

    return recipes.distinct()
