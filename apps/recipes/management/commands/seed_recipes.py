from django.core.management.base import BaseCommand

from apps.recipes.models import Recipe

RECIPES = [
    {
        "name": "Quinoa Egg Breakfast Bowl",
        "description": "High-protein breakfast with quinoa, eggs, avocado, and greens.",
        "meal_type": Recipe.MEAL_BREAKFAST,
        "prep_time_min": 18,
        "difficulty": Recipe.DIFFICULTY_EASY,
        "calories": 410,
        "protein_g": "24.00",
        "carbs_g": "38.00",
        "fat_g": "18.00",
        "fiber_g": "8.00",
        "is_bajo_ig": True,
        "ingredients": [
            "quinoa",
            "eggs",
            "avocado",
            "spinach",
            "tomato",
            "olive oil",
        ],
        "steps": [
            "Cook quinoa until fluffy.",
            "Scramble eggs with spinach.",
            "Serve with avocado, tomato, and olive oil.",
        ],
    },
    {
        "name": "Tofu Berry Breakfast Skillet",
        "description": "Savory tofu scramble with berries on the side.",
        "meal_type": Recipe.MEAL_BREAKFAST,
        "prep_time_min": 15,
        "difficulty": Recipe.DIFFICULTY_EASY,
        "calories": 360,
        "protein_g": "22.00",
        "carbs_g": "32.00",
        "fat_g": "15.00",
        "fiber_g": "7.00",
        "is_bajo_ig": True,
        "ingredients": ["tofu", "zucchini", "spinach", "blueberries", "olive oil"],
        "steps": [
            "Crumble tofu and cook with zucchini and spinach.",
            "Serve with fresh blueberries.",
        ],
    },
    {
        "name": "Turkey Sweet Potato Plate",
        "description": "Lean turkey with roasted sweet potato and broccoli.",
        "meal_type": Recipe.MEAL_LUNCH,
        "prep_time_min": 30,
        "difficulty": Recipe.DIFFICULTY_EASY,
        "calories": 540,
        "protein_g": "42.00",
        "carbs_g": "48.00",
        "fat_g": "18.00",
        "fiber_g": "9.00",
        "is_bajo_ig": True,
        "ingredients": ["turkey breast", "sweet potato", "broccoli", "olive oil"],
        "steps": [
            "Roast sweet potato and broccoli.",
            "Grill turkey breast.",
            "Plate together with olive oil.",
        ],
    },
    {
        "name": "Salmon Lentil Lunch",
        "description": "Grilled salmon with lentils, cucumber, and herbs.",
        "meal_type": Recipe.MEAL_LUNCH,
        "prep_time_min": 28,
        "difficulty": Recipe.DIFFICULTY_MEDIUM,
        "calories": 560,
        "protein_g": "40.00",
        "carbs_g": "42.00",
        "fat_g": "24.00",
        "fiber_g": "12.00",
        "is_bajo_ig": True,
        "ingredients": ["salmon", "lentils", "cucumber", "parsley", "lemon"],
        "steps": [
            "Cook lentils until tender.",
            "Grill salmon with lemon.",
            "Serve with cucumber and parsley.",
        ],
    },
    {
        "name": "Chicken Chickpea Salad",
        "description": "Chicken breast salad with chickpeas and crunchy vegetables.",
        "meal_type": Recipe.MEAL_LUNCH,
        "prep_time_min": 22,
        "difficulty": Recipe.DIFFICULTY_EASY,
        "calories": 510,
        "protein_g": "45.00",
        "carbs_g": "36.00",
        "fat_g": "16.00",
        "fiber_g": "10.00",
        "is_bajo_ig": True,
        "ingredients": [
            "chicken breast",
            "chickpeas",
            "lettuce",
            "carrot",
            "olive oil",
        ],
        "steps": [
            "Grill chicken breast.",
            "Toss vegetables and chickpeas.",
            "Top salad with sliced chicken.",
        ],
    },
    {
        "name": "Beef Cauliflower Dinner",
        "description": "Lean beef with cauliflower rice and green beans.",
        "meal_type": Recipe.MEAL_DINNER,
        "prep_time_min": 32,
        "difficulty": Recipe.DIFFICULTY_MEDIUM,
        "calories": 520,
        "protein_g": "46.00",
        "carbs_g": "22.00",
        "fat_g": "24.00",
        "fiber_g": "8.00",
        "is_bajo_ig": True,
        "ingredients": [
            "lean beef",
            "cauliflower",
            "green beans",
            "garlic",
            "olive oil",
        ],
        "steps": [
            "Cook lean beef with garlic.",
            "Pulse cauliflower into rice and saute.",
            "Serve with steamed green beans.",
        ],
    },
    {
        "name": "Cod Bean Dinner",
        "description": "Baked cod with white beans and roasted vegetables.",
        "meal_type": Recipe.MEAL_DINNER,
        "prep_time_min": 35,
        "difficulty": Recipe.DIFFICULTY_MEDIUM,
        "calories": 500,
        "protein_g": "43.00",
        "carbs_g": "40.00",
        "fat_g": "14.00",
        "fiber_g": "11.00",
        "is_bajo_ig": True,
        "ingredients": ["cod", "white beans", "zucchini", "bell pepper", "olive oil"],
        "steps": [
            "Bake cod with olive oil.",
            "Warm beans with vegetables.",
            "Serve cod over bean mixture.",
        ],
    },
    {
        "name": "Chicken Quinoa Dinner",
        "description": "Chicken, quinoa, and roasted vegetables for a balanced dinner.",
        "meal_type": Recipe.MEAL_DINNER,
        "prep_time_min": 30,
        "difficulty": Recipe.DIFFICULTY_EASY,
        "calories": 535,
        "protein_g": "44.00",
        "carbs_g": "45.00",
        "fat_g": "17.00",
        "fiber_g": "8.00",
        "is_bajo_ig": True,
        "ingredients": [
            "chicken breast",
            "quinoa",
            "eggplant",
            "zucchini",
            "olive oil",
        ],
        "steps": [
            "Cook quinoa.",
            "Roast vegetables.",
            "Grill chicken and serve together.",
        ],
    },
    {
        "name": "Egg Tuna Snack Cups",
        "description": "Protein snack with tuna and egg in lettuce cups.",
        "meal_type": Recipe.MEAL_SNACK,
        "prep_time_min": 10,
        "difficulty": Recipe.DIFFICULTY_EASY,
        "calories": 210,
        "protein_g": "22.00",
        "carbs_g": "4.00",
        "fat_g": "11.00",
        "fiber_g": "2.00",
        "is_bajo_ig": True,
        "ingredients": ["tuna", "egg", "lettuce", "celery", "lemon"],
        "steps": [
            "Mix tuna, chopped egg, celery, and lemon.",
            "Spoon into lettuce cups.",
        ],
    },
    {
        "name": "Hummus Veggie Snack",
        "description": "Chickpea hummus with cucumber and carrot sticks.",
        "meal_type": Recipe.MEAL_SNACK,
        "prep_time_min": 12,
        "difficulty": Recipe.DIFFICULTY_EASY,
        "calories": 230,
        "protein_g": "11.00",
        "carbs_g": "24.00",
        "fat_g": "10.00",
        "fiber_g": "7.00",
        "is_bajo_ig": True,
        "ingredients": ["chickpeas", "tahini", "cucumber", "carrot", "lemon"],
        "steps": [
            "Blend chickpeas with tahini and lemon.",
            "Serve with cucumber and carrot sticks.",
        ],
    },
    {
        "name": "Turkey Cucumber Rolls",
        "description": "Lean turkey wrapped with cucumber and avocado.",
        "meal_type": Recipe.MEAL_SNACK,
        "prep_time_min": 8,
        "difficulty": Recipe.DIFFICULTY_EASY,
        "calories": 190,
        "protein_g": "18.00",
        "carbs_g": "8.00",
        "fat_g": "9.00",
        "fiber_g": "4.00",
        "is_bajo_ig": True,
        "ingredients": ["turkey breast", "cucumber", "avocado", "lettuce"],
        "steps": [
            "Slice cucumber and avocado.",
            "Roll turkey with vegetables and lettuce.",
        ],
    },
    {
        "name": "Shrimp Avocado Lunch",
        "description": "Shrimp salad with avocado, greens, and quinoa.",
        "meal_type": Recipe.MEAL_LUNCH,
        "prep_time_min": 20,
        "difficulty": Recipe.DIFFICULTY_EASY,
        "calories": 505,
        "protein_g": "38.00",
        "carbs_g": "34.00",
        "fat_g": "22.00",
        "fiber_g": "9.00",
        "is_bajo_ig": True,
        "ingredients": ["shrimp", "avocado", "quinoa", "spinach", "lime"],
        "steps": [
            "Cook shrimp with lime.",
            "Prepare quinoa and spinach.",
            "Top with avocado.",
        ],
    },
]


class Command(BaseCommand):
    help = "Seed Root Phase 1 recipes."

    def handle(self, *args, **options):
        created = 0
        updated = 0

        for data in RECIPES:
            defaults = {
                **data,
                "is_sin_tacc": True,
                "is_sin_lactosa": True,
                "is_sin_azucar": True,
                "is_published": True,
            }
            recipe, was_created = Recipe.objects.update_or_create(
                name=data["name"],
                defaults=defaults,
            )
            if was_created:
                created += 1
            else:
                updated += 1

        self.stdout.write(
            self.style.SUCCESS(f"Seeded recipes: {created} created, {updated} updated.")
        )
