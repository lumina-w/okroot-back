from collections import defaultdict

from .models import Recipe, RecipeFavorite, RecipeIngredient


def get_shopping_list(user) -> dict:
    """Aggregate ingredients across the user's favorited recipes.

    Deduplicates by (lowercased name, unit). When entries share name+unit,
    quantities are summed; mixed-unit duplicates stay as separate rows.
    Returns {"recipes_included": [...], "ingredients": {category: [...]}}.
    """
    favorite_recipe_ids = list(
        RecipeFavorite.objects.filter(user=user).values_list("recipe_id", flat=True)
    )
    if not favorite_recipe_ids:
        return {"recipes_included": [], "ingredients": {}}

    ingredients_qs = RecipeIngredient.objects.filter(
        recipe_id__in=favorite_recipe_ids
    ).select_related("recipe")

    # Keyed by (name_lower, unit_lower) → merged dict for dedupe within a unit.
    merged: dict = {}
    for ing in ingredients_qs:
        key = (ing.name.strip().lower(), (ing.unit or "").strip().lower())
        if key in merged:
            existing = merged[key]
            if ing.quantity is not None and existing["quantity"] is not None:
                existing["quantity"] += ing.quantity
            elif ing.quantity is not None:
                existing["quantity"] = ing.quantity
        else:
            merged[key] = {
                "name": ing.name,
                "quantity": ing.quantity,
                "unit": ing.unit,
                "category": ing.category,
            }

    by_category: dict = defaultdict(list)
    for entry in merged.values():
        category = entry.pop("category")
        by_category[category].append(entry)
    for items in by_category.values():
        items.sort(key=lambda x: x["name"].lower())

    recipes_included = list(
        ingredients_qs.order_by("recipe__name")
        .values("recipe_id", "recipe__name")
        .distinct()
    )
    recipes_payload = [
        {"id": r["recipe_id"], "name": r["recipe__name"]} for r in recipes_included
    ]

    return {
        "recipes_included": recipes_payload,
        "ingredients": dict(by_category),
    }


def find_recipes_from_fridge(fridge_ingredients, *, local_only=False) -> list[dict]:
    """Return recipes whose every ingredient appears in the fridge list.

    Match is case-insensitive substring: a recipe ingredient "tomato" matches
    a fridge item "cherry tomatoes". Recipes with zero ingredients are
    excluded (cannot verify). When local_only is True, recipes flagged as
    requires_specialty_ingredients are also excluded.
    """
    normalized_fridge = [
        item.strip().lower() for item in fridge_ingredients if item and item.strip()
    ]
    if not normalized_fridge:
        return []

    recipes = Recipe.objects.prefetch_related("ingredients")
    if local_only:
        recipes = recipes.filter(requires_specialty_ingredients=False)

    matches = []
    for recipe in recipes:
        ingredients = list(recipe.ingredients.all())
        if not ingredients:
            continue
        all_match = True
        matched_names = []
        for ing in ingredients:
            needle = ing.name.strip().lower()
            if not needle:
                all_match = False
                break
            if not any(needle in fridge_item for fridge_item in normalized_fridge):
                all_match = False
                break
            matched_names.append(ing.name)
        if all_match:
            matches.append(
                {
                    "id": recipe.id,
                    "name": recipe.name,
                    "slug": recipe.slug,
                    "requires_specialty_ingredients": recipe.requires_specialty_ingredients,
                    "matched_ingredients": matched_names,
                }
            )

    matches.sort(key=lambda r: r["name"].lower())
    return matches
