ACTIVITY_MULTIPLIERS = {
    'sedentary': 1.2,
    'light': 1.375,
    'moderate': 1.55,
    'active': 1.725,
    'very_active': 1.9,
}


def calculate_tdee(weight_kg, height_cm, age, activity_level, sex='female'):
    """Mifflin-St Jeor equation. Returns TDEE as int (rounded)."""
    if sex == 'female':
        bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) - 161
    else:
        bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) + 5
    multiplier = ACTIVITY_MULTIPLIERS.get(activity_level, 1.2)
    return round(bmr * multiplier)


def calculate_calorie_target(tdee, fit_goal):
    """Applies fit-goal offset to TDEE. reduce_fat never goes below 1200."""
    if fit_goal == 'reduce_fat':
        return max(tdee - 300, 1200)
    if fit_goal == 'build_muscle':
        return tdee + 250
    return tdee
