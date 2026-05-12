from collections import defaultdict

from .models import RecipeFavorite, RecipeIngredient


def get_shopping_list(user) -> dict:
    """Aggregate ingredients across the user's favorited recipes.

    Deduplicates by (lowercased name, unit). When entries share name+unit,
    quantities are summed; mixed-unit duplicates stay as separate rows.
    Returns {"recipes_included": [...], "ingredients": {category: [...]}}.
    """
    favorite_recipe_ids = list(
        RecipeFavorite.objects.filter(user=user).values_list('recipe_id', flat=True)
    )
    if not favorite_recipe_ids:
        return {'recipes_included': [], 'ingredients': {}}

    ingredients_qs = (
        RecipeIngredient.objects
        .filter(recipe_id__in=favorite_recipe_ids)
        .select_related('recipe')
    )

    # Keyed by (name_lower, unit_lower) → merged dict for dedupe within a unit.
    merged: dict = {}
    for ing in ingredients_qs:
        key = (ing.name.strip().lower(), (ing.unit or '').strip().lower())
        if key in merged:
            existing = merged[key]
            if ing.quantity is not None and existing['quantity'] is not None:
                existing['quantity'] += ing.quantity
            elif ing.quantity is not None:
                existing['quantity'] = ing.quantity
        else:
            merged[key] = {
                'name': ing.name,
                'quantity': ing.quantity,
                'unit': ing.unit,
                'category': ing.category,
            }

    by_category: dict = defaultdict(list)
    for entry in merged.values():
        category = entry.pop('category')
        by_category[category].append(entry)
    for items in by_category.values():
        items.sort(key=lambda x: x['name'].lower())

    recipes_included = list(
        ingredients_qs.order_by('recipe__name')
        .values('recipe_id', 'recipe__name')
        .distinct()
    )
    recipes_payload = [
        {'id': r['recipe_id'], 'name': r['recipe__name']} for r in recipes_included
    ]

    return {
        'recipes_included': recipes_payload,
        'ingredients': dict(by_category),
    }
