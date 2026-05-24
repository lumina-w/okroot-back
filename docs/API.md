# Root API — endpoint reference

Esta es la referencia técnica de todos los endpoints. La doc viva
(generada por drf-spectacular) está en:

- Swagger UI: `/api/schema/swagger/`
- ReDoc: `/api/schema/redoc/`
- JSON schema: `/api/schema/`

## Convenciones generales

**Base URL:** `https://root.up.railway.app/api/` (prod) ·
`http://127.0.0.1:8000/api/` (dev).

**Autenticación:** JWT vía SimpleJWT.

```http
Authorization: Bearer <access_token>
```

**Lifetimes (hardcoded):** access 60 min · refresh 7 días, rotativo
(el viejo se blacklistea cuando se usa).

**Envelope de respuesta:**

```json
// Éxito
{ "data": ..., "message": "..." }

// Error
{ "error": "...", "detail": "..." }
```

**Throttling:** 20/h anon · 200/h user (DRF). Login adicionalmente
protegido por django-axes (5 intentos / 10 min por IP → 429).

---

## `users` — `/api/auth/`

### POST /api/auth/register/

Registra un nuevo usuario y devuelve un par de tokens JWT. El usuario se crea
con `is_email_verified=false` y se le envía un email con un link de
confirmación (vence en 24h). Los tokens se devuelven igual — la confirmación
no bloquea el login.

**Autenticación:** No requerida.

**Request body:**
```json
{
  "email": "usuario@example.com",
  "name": "Valentina",
  "password": "min8chars"
}
```

**Response 201:**
```json
{
  "access": "...",
  "refresh": "...",
  "user": {
    "id": 1,
    "email": "usuario@example.com",
    "name": "Valentina",
    "is_celiaca": false,
    "is_diabetica": false,
    "is_lactosa": false,
    "fit_goal": "none",
    "weight_kg": null,
    "height_cm": null,
    "age": null,
    "activity_level": "sedentary",
    "tdee_kcal": null,
    "daily_calorie_target": null,
    "is_pro": false,
    "prefer_local_ingredients": false,
    "onboarding_complete": false,
    "is_email_verified": false,
    "date_joined": "2026-05-13T17:38:26Z"
  }
}
```

**Errores:** `400` (email ya existe, contraseña corta, datos inválidos).

---

### POST /api/auth/confirm-email/

Confirma la dirección de email de un usuario. El frontend lee `uid` y `token`
del querystring del link enviado por mail y los reenvía acá.

**Autenticación:** No requerida.

**Request body:**
```json
{ "uid": "<uidb64>", "token": "<token>" }
```

**Response 200:**
```json
{ "data": null, "message": "Email confirmed successfully." }
```

Idempotente: si el email ya estaba confirmado, devuelve `200` igual.

**Errores:** `400` (token inválido o expirado, uid mal formado, usuario
inexistente, faltan campos).

---

### POST /api/auth/login/

Autentica y devuelve tokens. Protegido por django-axes.

**Autenticación:** No requerida.

**Request body:**
```json
{ "email": "usuario@example.com", "password": "..." }
```

**Response 200:** mismo shape que `/register/` (access + refresh + user).

**Errores:** `400` (request mal formado), `401` (credenciales inválidas),
`429` (5 intentos fallidos en 10 min — bloqueo por IP).

---

### POST /api/auth/refresh/

Rota el refresh token. El refresh anterior queda blacklisted.

**Autenticación:** No requerida.

**Request body:**
```json
{ "refresh": "<refresh_token>" }
```

**Response 200:**
```json
{ "access": "<new_access>", "refresh": "<new_refresh>" }
```

**Errores:** `401` (refresh inválido, expirado o ya blacklisted).

---

### POST /api/auth/logout/

Blacklistea el refresh token actual.

**Autenticación:** Requerida.

**Request body:**
```json
{ "refresh": "<refresh_token>" }
```

**Response 200:**
```json
{ "data": null, "message": "Logged out successfully." }
```

**Errores:** `400` (falta `refresh` o token inválido), `401`.

---

### POST /api/auth/password-reset/

Pide un email de restablecimiento de contraseña. Responde siempre `200`,
exista o no la cuenta, para no filtrar qué emails están registrados. El email
contiene un link a `FRONTEND_PASSWORD_RESET_URL?uid=<uid>&token=<token>`.

**Autenticación:** No requerida.

**Request body:**
```json
{ "email": "user@example.com" }
```

**Response 200:**
```json
{ "data": null, "message": "If an account exists for that email, a reset link has been sent." }
```

**Errores:** `400` (email mal formado).

---

### POST /api/auth/password-reset-confirm/

Valida el token y cambia la contraseña. El token es de un solo uso (cambiar la
contraseña lo invalida) y expira según `PASSWORD_RESET_TIMEOUT` (3 días por
defecto).

**Autenticación:** No requerida.

**Request body:**
```json
{ "uid": "<uid>", "token": "<token>", "new_password": "<nueva>" }
```

**Response 200:**
```json
{ "data": null, "message": "Password reset successful." }
```

**Errores:** `400` (token inválido/expirado, uid inválido, o contraseña débil).

---

### GET /api/auth/me/

Devuelve el perfil del usuario autenticado.

**Autenticación:** Requerida.

**Response 200:**
```json
{
  "data": { ... mismo shape que `user` en /register/ ... },
  "message": "User profile retrieved."
}
```

**Errores:** `401`.

---

### PATCH /api/auth/profile/

Actualiza campos del perfil. Recalcula TDEE y `daily_calorie_target`
automáticamente si cambia algún input (`weight_kg`, `height_cm`, `age`,
`activity_level`, `fit_goal`).

**Autenticación:** Requerida.

**Request body** (todos opcionales):
```json
{
  "name": "...",
  "weight_kg": 65,
  "height_cm": 168,
  "age": 28,
  "activity_level": "moderate",
  "fit_goal": "reduce_fat",
  "is_celiaca": true,
  "is_diabetica": false,
  "is_lactosa": false,
  "prefer_local_ingredients": false
}
```

**Response 200:** perfil actualizado, mismo shape que `/me/`.

**Errores:** `400` (valores inválidos), `401`.

---

### POST /api/auth/onboarding/

Completa el flujo de onboarding nutricional. Setea condiciones, datos
físicos y fit goal en una sola llamada, calcula TDEE + target calórico,
y marca `onboarding_complete = true`.

**Autenticación:** Requerida.

**Request body:**
```json
{
  "weight_kg": 65,
  "height_cm": 168,
  "age": 28,
  "activity_level": "moderate",
  "fit_goal": "reduce_fat",
  "is_celiaca": true,
  "is_diabetica": false,
  "is_lactosa": false
}
```

**Response 200:** perfil completo con `tdee_kcal` y
`daily_calorie_target` calculados.

**Errores:** `400`, `401`.

---

### GET /api/auth/triggers/

Lista los `UserTrigger` del usuario (ingredientes que le producen
reacción confirmada).

**Autenticación:** Requerida.

**Response 200:**
```json
{
  "data": [
    {
      "id": 1,
      "ingredient_name": "maltodextrina",
      "condition": "celiac",
      "confirmed": true,
      "notes": "",
      "created_at": "2026-05-13T17:38:26Z"
    }
  ],
  "message": "Triggers retrieved."
}
```

---

### POST /api/auth/triggers/

Crea un nuevo trigger. Único por `(user, ingredient_name, condition)`.

**Autenticación:** Requerida.

**Request body:**
```json
{
  "ingredient_name": "maltodextrina",
  "condition": "celiac",
  "confirmed": true,
  "notes": ""
}
```

Choices de `condition`: `celiac`, `diabetes`, `lactose`.

**Response 201:** el trigger creado.

**Errores:** `400` (datos inválidos o trigger duplicado), `401`.

---

### DELETE /api/auth/triggers/{pk}/

Borra un trigger del usuario actual.

**Autenticación:** Requerida.

**Response 204:** sin body.

**Errores:** `401`, `404` (no existe o no le pertenece).

---

## `scanner` — `/api/scanner/`

### POST /api/scanner/analyze/

Analiza la etiqueta nutricional de un producto vía Anthropic. Aplica
overrides de triggers personales del usuario al resultado.

**Autenticación:** Requerida.

**Rate limit:** 30 escaneos / mes calendario para usuarios free. Sin
límite para Pro. El cupo se cuenta con un contador persistente en
`Subscription.scans_used` que se resetea el día 1 de cada mes a las
00:00:00 UTC (reset perezoso, sin cron). Borrar un escaneo **no**
devuelve cupo. Un escaneo que cae en fallback por error de Anthropic
**no** consume cupo. Ver `GET /api/payments/subscription/` para el
remanente.

**Request body:**
```json
{
  "image_base64": "<base64-encoded image>",
  "media_type": "image/jpeg",
  "idempotency_key": "uuid-v4-optional"
}
```

`media_type` ∈ `image/jpeg`, `image/png`, `image/webp`. La imagen no
puede superar 5 MB ni tener magic bytes inválidos.

**Response 201:**
```json
{
  "data": {
    "id": 1,
    "product_name": "Galletas",
    "brand": "Gallo",
    "verdict": "ok",
    "risk_level": "safe",
    "unreadable_reason": null,
    "cross_contamination_warning": false,
    "triggered_conditions": [],
    "hidden_ingredients": [],
    "suggested_complements": [],
    "macros": {
      "serving": "30g",
      "kcal": 130,
      "protein_g": 2.5,
      "carbs_g": 28.0,
      "fat_g": 1.0
    },
    "analysis_text": "Producto apto. ...",
    "thumbnail_url": "",
    "tokens_used": 230,
    "idempotency_key": "uuid...",
    "synced_at": "2026-05-13T18:00:00Z",
    "created_at": "2026-05-13T18:00:00Z"
  },
  "message": "Scan analysis created."
}
```

`verdict`: `ok` · `caution` · `no` · `needs_complement` · `unknown`.
`risk_level`: `safe` · `trace_risk` · `contains` · `needs_complement` · `unknown`.
`brand`: marca parseada de la etiqueta, o `""` si no se detecta.
`macros`: datos nutricionales por porción cuando la etiqueta muestra
tabla, o `null` si no hay tabla (nunca se inventan). Claves posibles:
`serving` (str), `kcal`/`protein_g`/`carbs_g`/`fat_g`/`fiber_g`/`sugars_g`
(float).
`unreadable_reason`: por qué el modelo de visión no pudo leer la
etiqueta. Sólo se setea cuando `verdict=unknown` por imagen ilegible;
`null` en escaneos legibles y en el fallback por error de servicio.
Valores: `blurry` · `low_resolution` · `poor_lighting` · `glare` ·
`cropped_text` · `no_ingredients_list`. Cuando `verdict=unknown`,
`analysis_text` **siempre** trae una causa concreta y accionable en
español (ej: "Foto borrosa: volvé a enfocar la lista de ingredientes…") —
nunca queda vacío ni dice "desconocido".

Si Anthropic falla, devuelve `201` con `verdict=unknown`,
`unreadable_reason=null` y `analysis_text` con mensaje de fallback de
servicio — nunca `5xx`.

**Errores:** `400` (imagen inválida), `401`, `429` (cupo mensual agotado),
`503` (error catastrófico al construir la respuesta).

---

### GET /api/scanner/history/

Lista paginada de los escaneos del usuario.

**Autenticación:** Requerida.

**Query params:** `page` (default 1). Page size: 10.

**Response 200:** respuesta paginada estándar de DRF:
```json
{
  "count": 25,
  "next": "...?page=2",
  "previous": null,
  "results": [ { ... ScanEntry ... } ]
}
```

---

### GET /api/scanner/history/{pk}/

Trae un escaneo específico.

**Autenticación:** Requerida.

**Response 200:** envelope con `data: ScanEntry`.

**Errores:** `401`, `403` (no le pertenece), `404`.

---

### DELETE /api/scanner/history/{pk}/

Borra un escaneo.

**Autenticación:** Requerida.

**Response 204.**

**Errores:** `401`, `403`, `404`.

---

## `diary` — `/api/diary/`

### GET /api/diary/ · GET /api/diary/day/

Trae el `DayLog` de una fecha (o crea uno vacío). Incluye todas las
`MealEntry` del día más totales agregados. Las dos rutas son equivalentes:
`day/` es el alias que usa el frontend.

**Autenticación:** Requerida.

**Query params:** `date=YYYY-MM-DD` (default: hoy).

**Response 200:**
```json
{
  "data": {
    "id": 1,
    "date": "2026-05-13",
    "entries": [ { ... MealEntry ... } ],
    "total_calories": 1850,
    "total_protein": "120.0",
    "total_carbs": "180.0",
    "total_fat": "55.0",
    "total_fiber": "30.0"
  },
  "message": "Day log retrieved."
}
```

---

### POST /api/diary/day/

Agrega una `MealEntry` a un día y devuelve la entrada creada junto con el
`DayLog` actualizado (totales recalculados). La fecha se toma del body
(`date`), si no del query param `?date=`, y si no, de hoy.

**Autenticación:** Requerida.

**Request body:**
```json
{
  "meal_type": "breakfast",
  "food_name": "Avena con frutos rojos",
  "quantity": 100,
  "unit": "g"
}
```

`meal_type` ∈ `breakfast`, `lunch`, `dinner`, `snack`. Sólo `meal_type` y
`food_name` son obligatorios; `quantity`, `unit`, las macros, `recipe`,
`notes` e `idempotency_key` son opcionales.

**Response 201:**
```json
{
  "data": {
    "meal_entry": { "...": "MealEntry creada" },
    "day_log": { "...": "DayLog del día con totales y entries" }
  },
  "message": "Meal entry added to day."
}
```

**Errores:** `400` (falta `meal_type`/`food_name`, fecha inválida), `401`.

---

### POST /api/diary/entries/

Crea una `MealEntry`. Si `date` no se pasa, usa hoy.

**Autenticación:** Requerida.

**Request body:**
```json
{
  "date": "2026-05-13",
  "meal_type": "lunch",
  "food_name": "Pollo con quinoa",
  "estimated_calories": 520,
  "protein_g": "45.0",
  "carbs_g": "55.0",
  "fat_g": "12.0",
  "fiber_g": "8.0",
  "recipe": 42,
  "notes": "",
  "idempotency_key": "uuid-v4-optional"
}
```

`meal_type` ∈ `breakfast`, `lunch`, `dinner`, `snack`. Sólo `meal_type` y
`food_name` son obligatorios; el resto es opcional.

**Response 201:** la entrada creada (envelope).

**Errores:** `400`, `401`.

---

### GET /api/diary/entries/{pk}/

Trae una `MealEntry` por id.

**Errores:** `401`, `403` (no le pertenece), `404`.

---

### PATCH /api/diary/entries/{pk}/

Update parcial. `idempotency_key` se ignora en update (inmutable).

**Errores:** `400`, `401`, `403`, `404`.

---

### DELETE /api/diary/entries/{pk}/

Borra la entrada. **Response 204.**

**Errores:** `401`, `403`, `404`.

---

### GET /api/diary/week/

Resumen agregado de los últimos 7 días (anclados en hoy). Devuelve un
array de 7 entradas con macros totales por día.

**Autenticación:** Requerida.

**Response 200:**
```json
{
  "data": {
    "days": [
      {
        "date": "2026-05-07",
        "total_calories": 1850,
        "total_protein": "120.0",
        "total_carbs": "180.0",
        "total_fat": "55.0",
        "total_fiber": "30.0",
        "entries_count": 4
      }
    ]
  },
  "message": "Week summary retrieved."
}
```

---

### GET /api/diary/health/

Trae el `DailyHealthLog` de una fecha. Hace `get_or_create`, así que
siempre devuelve un log (con todos los campos null si no existía).

**Autenticación:** Requerida.

**Query params:** `date=YYYY-MM-DD` (default: hoy).

**Response 200:**
```json
{
  "data": {
    "id": 1,
    "date": "2026-05-13",
    "skin_status": "clear",
    "glucose_mg_dl": "95.0",
    "energy_level": 4,
    "notes": "",
    "created_at": "...",
    "updated_at": "..."
  },
  "message": "Health log retrieved."
}
```

Si el user es `is_diabetica=True`, `glucose_mg_dl` aparece primero en el
orden de las claves.

**Errores:** `400` (fecha mal formada), `401`.

---

### POST /api/diary/health/

Upsert del `DailyHealthLog` del día. `update_or_create` por `(user, date)`.

**Autenticación:** Requerida.

**Request body:**
```json
{
  "date": "2026-05-13",
  "skin_status": "mild",
  "glucose_mg_dl": "95.5",
  "energy_level": 4,
  "notes": "..."
}
```

`skin_status` ∈ `clear`, `mild`, `moderate`, `severe`.
`energy_level` ∈ 1..5.

**Response:** `201` si se creó, `200` si se actualizó.

**Errores:** `400`, `401`.

---

### GET /api/diary/health/week/

Última semana de health logs (7 días terminando hoy). Devuelve un objeto
plano por día. Para diabéticos, agrega `avg_glucose` con el promedio de
las lecturas no nulas.

**Autenticación:** Requerida.

**Response 200:**
```json
{
  "data": {
    "days": [
      {
        "id": 1,
        "date": "2026-05-07",
        "skin_status": "clear",
        "glucose_mg_dl": null,
        "energy_level": 4,
        "notes": "",
        "created_at": "...",
        "updated_at": "..."
      }
    ],
    "avg_glucose": 110.0
  },
  "message": "Health week retrieved."
}
```

`avg_glucose` solo aparece para usuarios `is_diabetica=True`.

---

## `recipes` — `/api/recipes/`

Todas las listas auto-filtran por las condiciones del usuario:

- `is_celiaca=True` → solo `is_sin_tacc=True`
- `is_lactosa=True` → solo `is_sin_lactosa=True`
- `is_diabetica=True` → solo `is_sin_azucar=True`
- `prefer_local_ingredients=True` → excluye recetas con
  `requires_specialty_ingredients=True`

Esto se aplica antes de cualquier filtro de query param.

### GET /api/recipes/

Lista paginada de recetas. Page size: 12.

**Autenticación:** Requerida.

**Query params (todos opcionales):**

| Param         | Tipo     | Notas                                      |
| ------------- | -------- | ------------------------------------------ |
| `meal_type`   | enum     | `breakfast`, `lunch`, `dinner`, `snack`    |
| `min_protein` | decimal  | proteína mínima en gramos                  |
| `max_prep`    | int      | tiempo de preparación máximo (min)         |
| `difficulty`  | enum     | `easy` o `medium`                          |
| `bajo_ig`     | bool     | solo recetas `is_bajo_ig=True`             |
| `favorites`   | bool     | solo recetas favoriteadas por el user      |
| `local_only`  | bool     | excluye specialty (igual que la preferencia del user) |

**Response 200:** paginada DRF (`count` / `next` / `previous` / `results`).
Para usuarios diabéticos, además agrega header
`X-Glycemic-Note: Las recetas mostradas son aptas para control glucémico...`.

**Errores:** `400` (filtros mal formados), `401`.

---

### GET /api/recipes/recommend/

Devuelve las **top 5** recetas recomendadas para el usuario, ordenadas por
relevancia (más proteína, luego más fibra, luego menor tiempo de prep).
Parte de las recetas ya seguras para el perfil del usuario (auto-filtro por
sus condiciones) y aplica filtros explícitos con lógica **AND**.

**Autenticación:** Requerida.

**Query params (todos opcionales):**

| Param          | Tipo       | Notas                                                                 |
| -------------- | ---------- | --------------------------------------------------------------------- |
| `restrictions` | CSV        | `celiaco`/`celíaco`, `diabetico`/`diabético`, `intolerante_lactosa`/`lactosa` (AND) |
| `macros`       | CSV        | `high_protein` (carbs < 30g), `low_carb` (carbs < 25g), `high_fiber` (fibra ≥ 6g) |
| `difficulty`   | enum       | `easy` o `medium`                                                     |
| `meal_type`    | enum       | `breakfast`, `lunch`, `dinner`, `snack`                               |
| `limit`        | int (1–20) | cantidad máxima de resultados (default 5)                             |

**Response 200:**
```json
{
  "data": [
    {
      "id": 8,
      "name": "Pechuga de pavo con quinua y brócoli",
      "description": "...",
      "meal_type": "lunch",
      "difficulty": "medium",
      "prep_time_min": 32,
      "image_url": null,
      "requires_specialty_ingredients": false,
      "macros": {
        "calories": 520,
        "protein_g": 50.0,
        "carbs_g": 40.0,
        "fat_g": 12.0,
        "fiber_g": 7.0
      },
      "dietary": {
        "is_sin_tacc": true,
        "is_sin_lactosa": true,
        "is_sin_azucar": true,
        "is_bajo_ig": true
      },
      "is_favorited": false
    }
  ],
  "message": "Top recommendations."
}
```

**Errores:** `400` (restricción/macro/dificultad no válida), `401`.

---

### GET /api/recipes/{pk}/

Detalle de una receta. Solo devuelve recetas que pasen el auto-filtro
del usuario.

**Response 200:** envelope con `data: Recipe`.

**Errores:** `401`, `404`.

---

### POST /api/recipes/{pk}/favorite/

Agrega una receta a favoritos. Idempotente — re-postear es seguro.

**Autenticación:** Requerida.

**Request body (opcional):**
```json
{ "idempotency_key": "uuid-v4-optional" }
```

**Response 201** si se creó, **200** si ya estaba en favoritos.
```json
{
  "data": {
    "id": 7,
    "recipe": 42,
    "idempotency_key": "uuid...",
    "synced_at": "..."
  },
  "message": "Agregado a favoritos."
}
```

**Errores:** `401`, `404`.

---

### DELETE /api/recipes/{pk}/favorite/

Saca la receta de favoritos. **Response 204.**

**Errores:** `401`, `404` (no estaba favoriteada).

---

### GET /api/recipes/shopping-list/

Genera shopping list automáticamente: ingredientes de favoritos +
recetas usadas en `MealEntry` de los últimos 7 días, deduplicados y
categorizados.

**Autenticación:** Requerida.

**Response 200:**
```json
{
  "data": {
    "generated_at": "2026-05-13T18:00:00Z",
    "total_items": 12,
    "categories": {
      "proteínas": ["pollo", "huevo"],
      "verduras": ["espinaca"],
      "carbohidratos": ["quinoa", "arroz"],
      "grasas": ["aceite de oliva"],
      "otros": []
    }
  },
  "message": "Shopping list generated."
}
```

---

## `insights` — `/api/insights/`

### GET /api/insights/weekly/

Resumen semanal de nutrición: promedios de macros, días en target,
streak actual, alertas, skin alert y (para diabéticos) `avg_glucose`.

**Autenticación:** Requerida.

**Response 200:**
```json
{
  "data": {
    "date_from": "2026-05-07",
    "date_to": "2026-05-13",
    "days": [
      {
        "date": "2026-05-07",
        "total_calories": 1850,
        "total_protein": 120.0,
        "skin_status": "clear",
        "glucose_mg_dl": null
      }
    ],
    "avg_calories": 1900.0,
    "avg_protein": 115.5,
    "avg_carbs": 180.0,
    "avg_fat": 55.0,
    "avg_fiber": 28.5,
    "days_on_target_calories": 5,
    "days_on_target_protein": 6,
    "days_logged": 7,
    "current_streak": 7,
    "alerts": ["..."],
    "skin_alert": null,
    "avg_glucose": 110.0
  },
  "message": "Weekly summary retrieved."
}
```

`avg_glucose` solo para diabéticos.

---

### GET /api/insights/streak/

Días consecutivos logueando comidas, contando hacia atrás desde hoy.

**Response 200:**
```json
{
  "data": {
    "current_streak": 5,
    "longest_streak": 12,
    "last_logged": "2026-05-13"
  },
  "message": "Streak retrieved."
}
```

`last_logged` es `null` si nunca registró.

---

### GET /api/insights/glycemic/

Datos de carga glucémica de los últimos 7 días. **Solo diabéticos.**

**Autenticación:** Requerida + `is_diabetica=True`.

**Response 200:**
```json
{
  "data": {
    "days": [
      {
        "date": "2026-05-07",
        "estimated_gl": 95.5,
        "classification": "medium",
        "total_carbs_g": 150.0,
        "has_recipe_data": true
      }
    ],
    "weekly_avg_gl": 88.3,
    "weekly_classification": "medium",
    "alert": null
  },
  "message": "Glycemic data retrieved."
}
```

`classification`: `low` (<80), `medium` (80–120), `high` (>120).

**Errores:** `401`, `403` (no diabético).

---

### GET /api/insights/water/

Glasses de agua del día actual. Hace `get_or_create`, así que siempre
devuelve un log (con `glasses=0` si no existía).

**Response 200:**
```json
{
  "data": {
    "id": 1,
    "date": "2026-05-13",
    "glasses": 5,
    "goal_reached": false,
    "percentage": 62
  },
  "message": "Water log retrieved."
}
```

---

### PATCH /api/insights/water/

Actualiza el contador de vasos de hoy. Máximo 8.

**Request body:**
```json
{ "glasses": 6 }
```

**Response 200:** el log actualizado.

**Errores:** `400` (`glasses > 8`), `401`.

---

### GET /api/insights/shopping-list/

Variante simple de shopping list (lista plana ordenada de strings, no
categorizada). La versión categorizada está en
`/api/recipes/shopping-list/`.

**Response 200:**
```json
{
  "data": {
    "recipes_included": [{ "id": 42, "name": "Pollo con quinoa" }],
    "ingredients": ["arroz", "espinaca", "pollo"]
  },
  "message": "Shopping list retrieved."
}
```

---

## `payments` — `/api/payments/`

Suscripciones Pro vía MercadoPago (LATAM, ARS) y Stripe (USD). El plan
gratuito se crea automáticamente al registrarse. Pro cuesta US$4.99/mes
y habilita escaneos ilimitados (el plan gratuito tope 30 escaneos / mes
calendario).

Datos de tarjeta nunca tocan el backend — solo se guarda el id externo
del proveedor en `external_subscription_id`.

### GET /api/payments/subscription/

Devuelve la suscripción del usuario actual.

**Autenticación:** Requerida.

**Response 200:**
```json
{
  "data": {
    "plan": "free",
    "status": "active",
    "current_period_end": null,
    "payment_method": null,
    "scans_used": 12,
    "scans_limit": 30,
    "scans_remaining": 18,
    "period": "month",
    "resets_at": "2026-06-01T00:00:00Z"
  },
  "message": "Suscripción obtenida."
}
```

Campos de cupo mensual del scanner: `scans_used` (contador del mes en
curso), `scans_limit` (tope free; `null` para Pro = ilimitado),
`scans_remaining` (`null` para Pro), `period` (siempre `"month"`),
`resets_at` (día 1 del mes siguiente, 00:00:00 UTC). El GET aplica el
reset perezoso, así que `scans_used` siempre refleja el mes actual.

### POST /api/payments/checkout/mercadopago/ · POST /api/payments/checkout/stripe/

Crea una sesión de checkout y devuelve la URL hospedada a la que el
frontend redirige.

**Autenticación:** Requerida.

**Request body:**
```json
{ "plan": "pro" }
```

**Response 200:**
```json
{
  "data": { "checkout_url": "https://checkout.stripe.com/..." },
  "message": "Checkout creado."
}
```

**Errores:** `400` (plan inválido), `401`, `502` (proveedor no disponible).

### POST /api/payments/webhook/mercadopago/ · POST /api/payments/webhook/stripe/

Reciben eventos de pago del proveedor. **Públicos** (sin JWT) — se
verifica la firma en cada request: HMAC `x-signature` para MercadoPago,
`stripe-signature` para Stripe.

Un pago aprobado (`payment.approved` / `checkout.session.completed`)
activa Pro por 30 días. Idempotentes por `external_subscription_id`:
una redelivery no otorga un segundo período. Siempre responden `200`
salvo firma inválida → `400`.

La renovación automática la maneja el comando `expire_subscriptions`
(cron): degrada a `free` toda suscripción Pro vencida y notifica por
email.

## `sync` — `/api/sync/`

### POST /api/sync/batch/

Drena la cola offline del PWA. Procesa operaciones FIFO. Idempotente
por `idempotency_key` — replays devuelven la entidad original sin
duplicar.

**Autenticación:** Requerida. Un JWT expirado devuelve `401` y obliga
al usuario a re-autenticarse — la sync no extiende lifetimes.

**Request body:**
```json
{
  "operations": [
    {
      "type": "meal",
      "endpoint": "/api/diary/entries/",
      "payload": {
        "meal_type": "lunch",
        "food_name": "Pollo con quinoa",
        "estimated_calories": 520
      },
      "idempotency_key": "uuid-v4"
    },
    {
      "type": "favorite",
      "endpoint": "/api/recipes/42/favorite/",
      "payload": { "recipe_id": 42 },
      "idempotency_key": "uuid-v4"
    }
  ]
}
```

`type` ∈ `scan`, `meal`, `favorite`. Máximo 100 operaciones por batch.

**Response 200:**
```json
{
  "data": {
    "synced": [
      {
        "index": 0,
        "idempotency_key": "uuid...",
        "type": "meal",
        "result": { ... entidad serializada ... }
      }
    ],
    "failed": [
      {
        "index": 1,
        "idempotency_key": "uuid...",
        "error": "Recipe 42 not found or not available."
      }
    ]
  },
  "message": "Sync batch processed."
}
```

Si una operación falla, las demás se procesan igual. La envolvente
siempre es `200` cuando el body es válido.

**Errores:** `400` (envelope inválido, operations vacío, payload no
es un objeto), `401`.

Más detalles arquitectónicos en `CLAUDE.md` § "Offline-first sync".
