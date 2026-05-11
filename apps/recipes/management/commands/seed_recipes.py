from django.core.management.base import BaseCommand

from apps.recipes.ingredient_availability import SPECIALTY_INGREDIENTS
from apps.recipes.models import Recipe


def _has_specialty(ingredients: list) -> bool:
    joined = " ".join(i.lower() for i in ingredients)
    return any(kw in joined for kw in SPECIALTY_INGREDIENTS)

RECIPES = [
    {
        "name": "Pechuga de pollo a la plancha con papas amarillas y espinacas",
        "meal_type": "lunch", "difficulty": "easy", "prep_time_min": 25,
        "calories": 520, "protein_g": "48.0", "carbs_g": "35.0", "fat_g": "12.0", "fiber_g": "6.0",
        "ingredients": [
            "300g pechuga de pollo", "200g papas amarillas hervidas",
            "150g espinacas frescas", "10ml aceite de oliva", "sal y pimienta",
        ],
        "steps": [
            "Hervir papas 15 min", "Salpimentar el pollo",
            "Cocinar en plancha 12 min (6 por lado)",
            "Saltear espinacas en aceite 3 min", "Servir junto",
        ],
    },
    {
        "name": "Huevos revueltos con tomate y pan tostado sin TACC",
        "meal_type": "breakfast", "difficulty": "easy", "prep_time_min": 10,
        "calories": 380, "protein_g": "22.0", "carbs_g": "28.0", "fat_g": "18.0", "fiber_g": "4.0",
        "ingredients": [
            "3 huevos", "100g tomate fresco", "40g pan sin TACC tostado",
            "10ml aceite de coco", "sal",
        ],
        "steps": [
            "Cortar tomate en cubos", "Calentar aceite en sartén",
            "Batir huevos y verter", "Revolver constantemente 4 min",
            "Agregar tomate el último minuto", "Servir con pan tostado",
        ],
    },
    {
        "name": "Filete de salmón con camote y brócoli",
        "meal_type": "dinner", "difficulty": "medium", "prep_time_min": 30,
        "calories": 580, "protein_g": "45.0", "carbs_g": "38.0", "fat_g": "20.0", "fiber_g": "7.0",
        "ingredients": [
            "200g salmón fresco", "150g camote", "120g brócoli",
            "15ml aceite de oliva", "limón, ajo, sal",
        ],
        "steps": [
            "Precalentar horno a 180°C", "Cortar camote en bastones, hervir 12 min",
            "Condimentar salmón con ajo, limón, sal", "Hornear salmón 15 min",
            "Cocinar brócoli al vapor 8 min", "Armar plato",
        ],
    },
    {
        "name": "Carne molida con zucchini y cebolla",
        "meal_type": "lunch", "difficulty": "easy", "prep_time_min": 20,
        "calories": 450, "protein_g": "42.0", "carbs_g": "12.0", "fat_g": "24.0", "fiber_g": "3.0",
        "ingredients": [
            "300g carne molida de res", "200g zucchini", "100g cebolla",
            "15ml aceite de oliva", "sal, pimienta, ajo",
        ],
        "steps": [
            "Picar zucchini y cebolla", "Calentar aceite",
            "Cocinar carne 8 min hasta dorar",
            "Agregar verduras, cocinar 10 min", "Condimentar y servir",
        ],
    },
    {
        "name": "Pechuga de pollo con arroz integral y zanahoria",
        "meal_type": "lunch", "difficulty": "easy", "prep_time_min": 35,
        "calories": 510, "protein_g": "46.0", "carbs_g": "42.0", "fat_g": "11.0", "fiber_g": "5.0",
        "ingredients": [
            "280g pechuga de pollo", "150g arroz integral cocido",
            "100g zanahoria", "10ml aceite de oliva", "caldo, sal",
        ],
        "steps": [
            "Cocinar arroz integral (45 min previos)", "Cortar zanahoria en juliana",
            "Salpimentar y cocinar pollo 12 min",
            "Agregar zanahoria, cocinar 8 min", "Servir con arroz",
        ],
    },
    {
        "name": "Atún fresco con batata y espárragos",
        "meal_type": "dinner", "difficulty": "medium", "prep_time_min": 28,
        "calories": 490, "protein_g": "44.0", "carbs_g": "36.0", "fat_g": "15.0", "fiber_g": "6.0",
        "ingredients": [
            "220g atún fresco", "150g batata", "100g espárragos frescos",
            "12ml aceite de oliva", "limón, sal",
        ],
        "steps": [
            "Hervir batata 15 min", "Salpimentar atún",
            "Cocinar a la plancha 8 min (4 por lado)",
            "Cocinar espárragos al vapor 6 min", "Servir con limón",
        ],
    },
    {
        "name": "Omelette con champiñones y tomate",
        "meal_type": "breakfast", "difficulty": "easy", "prep_time_min": 12,
        "calories": 320, "protein_g": "20.0", "carbs_g": "8.0", "fat_g": "22.0", "fiber_g": "2.0",
        "ingredients": [
            "3 huevos", "100g champiñones frescos", "80g tomate",
            "15ml aceite de coco", "sal, pimienta",
        ],
        "steps": [
            "Picar champiñones finamente", "Calentar aceite",
            "Cocinar champiñones 4 min", "Batir huevos, verter",
            "Doblar al dorado (3 min total)", "Agregar tomate fresco y servir",
        ],
    },
    {
        "name": "Pechuga de pavo con quinua y brócoli",
        "meal_type": "lunch", "difficulty": "medium", "prep_time_min": 32,
        "calories": 520, "protein_g": "50.0", "carbs_g": "40.0", "fat_g": "12.0", "fiber_g": "7.0",
        "ingredients": [
            "300g pechuga de pavo", "120g quinua cocida", "150g brócoli",
            "10ml aceite de oliva", "ajo, sal",
        ],
        "steps": [
            "Cocinar quinua (15 min previos)", "Marinar pavo en ajo y sal 10 min",
            "Cocinar a la plancha 14 min", "Cocinar brócoli al vapor 8 min", "Armar plato",
        ],
    },
    {
        "name": "Filete de res con batata y espinacas",
        "meal_type": "dinner", "difficulty": "easy", "prep_time_min": 25,
        "calories": 550, "protein_g": "48.0", "carbs_g": "35.0", "fat_g": "18.0", "fiber_g": "5.0",
        "ingredients": [
            "250g filete de res", "150g batata", "120g espinacas frescas",
            "12ml aceite de oliva", "sal, pimienta",
        ],
        "steps": [
            "Hervir batata 12 min", "Salpimentar filete",
            "Cocinar a la plancha 10 min (5 por lado)",
            "Saltear espinacas 3 min", "Servir",
        ],
    },
    {
        "name": "Claras de huevo con avena sin gluten y arándanos",
        "meal_type": "breakfast", "difficulty": "easy", "prep_time_min": 8,
        "calories": 280, "protein_g": "18.0", "carbs_g": "32.0", "fat_g": "6.0", "fiber_g": "5.0",
        "ingredients": [
            "4 claras de huevo", "40g avena sin gluten", "60g arándanos frescos",
            "1 pizca de canela", "agua",
        ],
        "steps": [
            "Cocinar avena 5 min", "Batir claras",
            "Cocinar claras en sartén 4 min",
            "Servir avena, claras y arándanos", "Espolvorear canela",
        ],
    },
    {
        "name": "Trucha con choclo y calabacín",
        "meal_type": "dinner", "difficulty": "medium", "prep_time_min": 30,
        "calories": 520, "protein_g": "42.0", "carbs_g": "38.0", "fat_g": "18.0", "fiber_g": "6.0",
        "ingredients": [
            "220g trucha fresca", "100g choclo desgranado", "120g calabacín",
            "20g mantequilla clarificada", "limón, sal",
        ],
        "steps": [
            "Hervir choclo 12 min", "Salpimentar trucha",
            "Cocinar en sartén con mantequilla clarificada 10 min",
            "Cocinar calabacín 8 min", "Servir con limón",
        ],
    },
    {
        "name": "Carne molida con champiñones y boniato",
        "meal_type": "lunch", "difficulty": "easy", "prep_time_min": 28,
        "calories": 480, "protein_g": "44.0", "carbs_g": "36.0", "fat_g": "16.0", "fiber_g": "5.0",
        "ingredients": [
            "300g carne molida de res", "150g boniato", "100g champiñones frescos",
            "12ml aceite de oliva", "ajo, sal, pimienta",
        ],
        "steps": [
            "Hervir boniato 15 min", "Picar champiñones", "Cocinar carne 8 min",
            "Agregar champiñones, cocinar 8 min", "Acompañar con boniato",
        ],
    },
    {
        "name": "Pechuga rellena de espinacas con puré de coliflor",
        "meal_type": "dinner", "difficulty": "medium", "prep_time_min": 35,
        "calories": 420, "protein_g": "46.0", "carbs_g": "18.0", "fat_g": "14.0", "fiber_g": "4.0",
        "ingredients": [
            "300g pechuga de pollo", "150g espinacas frescas",
            "200g coliflor", "12ml aceite de oliva", "ajo, sal",
        ],
        "steps": [
            "Hervir y triturar coliflor",
            "Hacer incisión en pechuga y rellenar con espinacas",
            "Salpimentar", "Cocinar 18 min en horno a 180°C", "Servir con puré",
        ],
    },
    {
        "name": "Salmón ahumado con huevo y aguacate",
        "meal_type": "breakfast", "difficulty": "easy", "prep_time_min": 10,
        "calories": 380, "protein_g": "28.0", "carbs_g": "6.0", "fat_g": "28.0", "fiber_g": "4.0",
        "ingredients": [
            "100g salmón ahumado", "2 huevos", "80g aguacate",
            "10ml aceite de oliva", "sal, pimienta, limón",
        ],
        "steps": [
            "Cocinar huevos (fried o poché) 5 min", "Cortar aguacate",
            "Armar plato con salmón, huevos y aguacate",
            "Rociar aceite de oliva y limón",
        ],
    },
    {
        "name": "Lomo de cerdo con camote y col rizada",
        "meal_type": "lunch", "difficulty": "medium", "prep_time_min": 32,
        "calories": 540, "protein_g": "48.0", "carbs_g": "38.0", "fat_g": "16.0", "fiber_g": "6.0",
        "ingredients": [
            "280g lomo de cerdo", "150g camote", "130g col rizada fresca",
            "12ml aceite de oliva", "romero, sal",
        ],
        "steps": [
            "Hervir camote 13 min", "Marinar lomo con romero y sal 10 min",
            "Cocinar lomo 16 min (8 por lado)", "Saltear col rizada 4 min", "Armar plato",
        ],
    },
    {
        "name": "Mero a la sal con papa blanca y brócoli",
        "meal_type": "dinner", "difficulty": "medium", "prep_time_min": 35,
        "calories": 460, "protein_g": "44.0", "carbs_g": "32.0", "fat_g": "14.0", "fiber_g": "5.0",
        "ingredients": [
            "250g mero fresco", "150g papa blanca", "120g brócoli",
            "sal gruesa", "limón",
        ],
        "steps": [
            "Cocinar papa 15 min", "Recubrir mero con sal gruesa",
            "Hornear a 180°C 20 min", "Cocinar brócoli al vapor 8 min",
            "Desalar mero y servir con limón",
        ],
    },
    {
        "name": "Snack proteico: almendras con huevo duro",
        "meal_type": "snack", "difficulty": "easy", "prep_time_min": 10,
        "calories": 220, "protein_g": "14.0", "carbs_g": "6.0", "fat_g": "16.0", "fiber_g": "3.0",
        "ingredients": ["2 huevos duros", "30g almendras crudas", "sal, pimienta"],
        "steps": ["Hervir huevos 10 min", "Pelar y salpimentar", "Servir con almendras"],
    },
    {
        "name": "Bife ancho con papas al horno y zucchini asado",
        "meal_type": "dinner", "difficulty": "easy", "prep_time_min": 30,
        "calories": 580, "protein_g": "50.0", "carbs_g": "36.0", "fat_g": "20.0", "fiber_g": "5.0",
        "ingredients": [
            "300g bife ancho", "150g papas al horno", "120g zucchini",
            "15ml aceite de oliva", "ajo, sal, pimienta",
        ],
        "steps": [
            "Precalentar horno a 200°C", "Cortar papas y zucchini",
            "Rociar con aceite, sal y ajo", "Hornear verduras 20 min",
            "Cocinar bife a la plancha 10 min", "Servir",
        ],
    },
]


class Command(BaseCommand):
    help = "Seed Root recipes (18 recetas reales)."

    def handle(self, *args, **options):
        if Recipe.objects.exists():
            self.stdout.write("Las recetas ya fueron cargadas. Saliendo sin duplicar.")
            return

        for data in RECIPES:
            Recipe.objects.create(
                is_sin_tacc=True,
                is_sin_lactosa=True,
                is_sin_azucar=True,
                is_bajo_ig=True,
                is_published=True,
                image_url=None,
                requires_specialty_ingredients=_has_specialty(data["ingredients"]),
                **data,
            )

        self.stdout.write(self.style.SUCCESS("18 recetas creadas correctamente."))
