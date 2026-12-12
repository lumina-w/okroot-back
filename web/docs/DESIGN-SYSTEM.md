# OKroot — Sistema de diseño oficial (v2.0)

> Fuente de verdad visual y de contenido para `okroot-front`. Reemplaza al sistema "Root v1.0" (`.claude/skills/root-design/`, `#7B4FD8`, voz rioplatense).
> Prototipo de referencia: `OKroot App.dc.html` (proyecto de diseño en Claude Design). Alineado con la landing **okroot.co**.

**Estado:** implementado en `okroot-front` (rama `feature/ui-design-system-v2`). Solo UI y diseño: la lógica, los hooks y las integraciones con el backend no cambiaron.
**Última actualización:** 2026-09-30

---

## 1. Principios

1. **Una foto, una respuesta clara.** El veredicto es el momento más fuerte de la app. Todo lo demás lo apoya.
2. **Restricciones compuestas.** Nunca se muestra una condición sola si el usuario tiene varias: el veredicto siempre cruza celiaquía + diabetes + lactosa, fila por fila.
3. **Herramienta, no app médica.** Se analiza, sugiere y alerta. No se diagnostica ni se prescribe.
4. **Misma marca que la landing.** Si algo se ve distinto a okroot.co, está mal.

---

## 2. Voz y contenido

- **Español de Colombia, tuteo:** `puedes`, `escanea`, `cuéntanos`. Nunca `vos`/`podés`.
- **Frases cortas, verbo primero:** `Escanear ahora`, `Agregar alimento`.
- **Sentence case** en botones, títulos y labels. MAYÚSCULAS solo en micro-labels (eyebrows de sección, 12px, tracking 0.08em).
- **Errores:** qué pasó + qué hacer. `Ese correo no parece válido.` · `No pudimos procesar el pago y no se te cobró nada. Prueba con otro medio.`
- **Estados vacíos:** invitan a actuar. `Todavía no escaneas nada` → `Escanear ahora`.
- **Disclaimer fijo en resultados:** `Es una ayuda para decidir, no reemplaza el criterio de tu médico.`
- **Marca:** siempre `OKroot` (OK en violeta 800 + root en tinta 500).
- **Unidades:** `28 g`, `420 kcal`, `98 mg/dl` (espacio + minúscula). Decimales con coma: `12,4`. Pesos: `$59.900 COP`.
- **Emoji:** solo en el acordeón de comidas del Diario (☀️ 🌤️ 🌙 🍎). En ningún otro lugar.
- **El contenido es fiel al backend.** Cifras, límites y planes salen de la API o de `constants.ts`; el diseño solo fija el copy alrededor (por ejemplo, la cuota del plan es mensual y se muestra con el límite real).

### Copy de veredictos

| Estado | Eyebrow | Número grande | Pill / historial | Marca |
|---|---|---|---|---|
| ok | Seguro para ti | **Sí** | Apto | ✓ |
| caution | Con cuidado | **Ojo** | Cuidado | ! |
| no | No apto para ti | **No** | No apto | ✕ |

`needs_complement` usa el estilo de `caution`. `unknown` usa un estilo neutro (`cream-deep` + `muted`, marca `?`, pill "Sin datos"). El diseño no define ninguno de los dos.

---

## 3. Color

### Marca

| Token | Hex | Uso |
|---|---|---|
| `primary` | `#9433EA` | CTA primario, estados activos, links, focus, progreso |
| `primary-hover` / `accent` | `#581C87` | Hover de CTA, texto sobre `violet-soft` |
| `violet-deep` | `#7A1FD9` | Texto de eyebrow pill |
| `violet-soft` | `#F3EDFF` | Fondos de icon tiles, chips, card seleccionada, card Pro |
| `violet-mist` | `#ECE1FF` | Fondo de tab activo en nav, pistas de progreso, gradiente del hero |
| `violet-on` | `#E9D4FF` | Texto secundario sobre gradiente violeta |
| `violet-line` | `#C9B3F2` | Borde punteado de zonas de captura/carga, línea de meta en gráficos |

### Superficies y texto

| Token | Hex | Uso |
|---|---|---|
| `cream` | `#FAF8F5` | Fondo base de toda pantalla |
| `cream-deep` | `#F4F0EA` | Divisores internos, pistas neutras |
| `cream-warm` | `#F3EEE5` | Fondo fuera del marco (desktop) |
| `white` | `#FFFFFF` | Cards, inputs |
| `ink` | `#141414` | Texto principal, chip/segmento activo, toasts, banner Pro |
| `ink-2` | `#2A2A2A` | Labels de formulario, texto largo |
| `muted` | `#646464` | Texto secundario |
| `faint` | `#6B665E` | Microcopy, disclaimers |
| `line` | `#E6E1D8` | Borde de cards y botones secundarios (1px) |
| `line-strong` | `#8C8780` | Borde de inputs (2px), iconos inactivos |

### Estados (veredicto)

| Estado | Fondo | Texto / icono |
|---|---|---|
| ok | `#EAF6EF` | `#047857` |
| caution | `#F7EFE2` | `#8A6326` (barra/gráfico: `#B8863A`) |
| no / danger | `#FBEDED` | `#B23B3B` |

> Nota: la landing no define verde ni ámbar. `ok` viene del código anterior (`--color-ok-text`), `caution` se derivó del honey anterior. **Pendiente de confirmar con marca.**

### Gradientes (los únicos permitidos)

- **Hero:** `radial-gradient(120% 520px at 0% 0%, #ECE1FF 0%, #FAF8F5 55%)`, en el fondo del scroll de cada pantalla (`.screen` y `body`).
- **Card destacada:** `linear-gradient(155deg, #9433EA 0%, #581C87 100%)` (`.bg-feature`), en el resumen de calorías del Diario, el perfil combinado del onboarding, el avatar, la barra de progreso del onboarding y los círculos de éxito.
- **Texto destacado:** `linear-gradient(135deg, #9433EA, #581C87)` con `background-clip:text` (`.text-gradient`). Una sola palabra por pantalla como máximo.

### Alias legados (temporales)

`globals.css` conserva alias que apuntan a los tokens nuevos para no romper código no migrado: `--color-violet`, `--color-deep`, `--color-purple`, `--color-purple-ink`, `--color-lavender`, `--color-mist`, `--color-neutral`, `--color-stone`, `--color-honey`, `--color-text`, `--color-border`, `--color-ok-text`, `--color-no-text`, `--color-danger`, más la escala tipográfica y de radios anterior (`text-display-*`, `text-data-*`, `text-caption`, `rounded-xl`, etc.). Se eliminan en la fase de limpieza.

---

## 4. Tipografía

- **Display:** Bricolage Grotesque 700–800. Se usa en títulos, números de macros, marca y veredicto.
- **Texto/UI:** Plus Jakarta Sans 400–600. Se usa en cuerpo, botones, labels y formularios.
- Las fuentes están autoalojadas (`public/fonts/*.woff2`, `@font-face` en `globals.css`).

| Rol | Fuente | Tamaño / peso / tracking / lh | Token |
|---|---|---|---|
| Veredicto (Sí/No/Ojo) | Bricolage | 64 / 800 / -0.06em / 0.85 | `text-verdict` |
| Título de pantalla (tab) | Bricolage | 40 / 800 / -0.045em / 1 | `text-title` |
| Título auth | Bricolage | 42 / 800 / -0.045em / 1 | `text-title-auth` |
| Título de detalle / onboarding | Bricolage | 34–36 / 800 / -0.04em / 1.02 | `text-title-detail` |
| Número de dato grande | Bricolage | 28–44 / 800 / -0.04em | — |
| Título de sección | Bricolage | 20–22 / 800 / -0.03em | `text-section` |
| Título de card | Bricolage | 17–19 / 700 / -0.02em | `text-card` |
| Macro en grilla | Bricolage | 18 / 700 | `text-card` |
| Cuerpo destacado | Jakarta | 15–16 / 400 / lh 1.55 | `text-body-lg`, `text-body` |
| Cuerpo | Jakarta | 14–15 / 400–500 | `text-body-sm`, `text-body` |
| Label de input | Jakarta | 13 / 600 / `ink-2` | `text-label` |
| Micro-label | Jakarta | 12 / 600 / 0.08em / MAYÚSCULAS / `muted` | `text-micro` |
| Nav label | Jakarta | 11 / 600 | `text-nav` |

---

## 5. Espaciado, radios y elevación

- **Escala:** base 4px. Valores más usados: 4 · 6 · 8 · 10 · 12 · 14 · 16 · 18 · 20 · 24 · 28 · 32.
- **Padding lateral de pantalla:** 20px (auth: 24px).
- **Zona segura superior:** 54px en pantallas con top bar y 56–60px en pantallas de detalle.
- **Zona segura inferior:** 120px en pantallas con nav.
- **Gap entre bloques:** 16–20px. Dentro de un card: 10–14px.

| Radio | Token | Uso |
|---|---|---|
| 9999px | `rounded-full` | Botones, chips, pills, segmented, avatar, stepper |
| 8px | `rounded-check` | Checkbox |
| 12px | `rounded-tile` | Icon tiles 40–44px |
| 16px | `rounded-input` | Inputs, avisos inline, macro tiles |
| 20px | `rounded-select` | Cards seleccionables, nav flotante, zona de captura |
| 24px | `rounded-card` | Card estándar |
| 28px | `rounded-hero` | Card de veredicto, card Pro, card de calorías, bottom sheet, modal |

**Sombras (solo 3):**
- CTA primario (`shadow-cta`): `0 8px 24px -8px rgba(148,51,234,.55)`.
- Card destacada (`shadow-feature`, veredicto, Pro, modal): `0 24px 60px -30px rgba(88,28,135,.35–.6)`.
- Nav flotante (`shadow-nav`): `0 12px 30px -18px rgba(59,15,94,.35)`.

**Bordes:** card `1px #E6E1D8` · input `2px #8C8780` (focus `#9433EA`) · seleccionado `2px #9433EA`.

---

## 6. Movimiento

- **Easing:** `cubic-bezier(0.22, 1, 0.36, 1)` (`--ease-soft`).
- **Botones:** 200ms. Al presionar: `scale(0.98)` en botones y `scale(0.99)` en cards.
- **Cambios de color / estado:** 150ms.
- **Entrada del veredicto:** `translateY(18px) → 0` + fade, en 600ms (`animate-verdict-in`).
- **Bottom sheet y modal:** 320ms (`animate-sheet-in`). Overlay: fade de 200ms (`animate-fade-in`).
- **Carga del escáner:** línea violeta de barrido (1,8s, loop, `animate-scan-line`) + spinner. Es el único loop infinito junto al de "Procesando tu pago".
- **`prefers-reduced-motion`:** reduce todas las animaciones a 0.01ms.

---

## 7. Iconografía

Se usa **Lucide** con stroke `1.8`, `linecap/linejoin: round` y sin relleno. Solo el corazón de favorito, el vaso de agua y el check activo llevan relleno.

| Tamaño | Uso |
|---|---|
| 14–16 | Inline, dentro de chips y steppers |
| 18 | Botones, back pill |
| 22 | Bottom nav, icon tiles |
| 26–28 | Captura, racha |

Iconos por superficie: Escáner `ScanLine` · Diario `BookOpen` · Recetas `ChefHat` · Insights `BarChart3` · Pro `Crown` · Mercado `ShoppingBag` · Cámara `Camera` · Subir `ImagePlus`/`Upload` · Favorito `Heart` · Borrar `Trash2` · Buscar `Search` · Regenerar `RefreshCw` · Condiciones `Wheat` / `Droplet` / `Milk`.

---

## 8. Componentes

Cada entrada indica el componente que lo implementa. Los componentes viven en el paquete `@okroot/ui` (`ui/src/` en la raíz del monorepo), salvo `BackButton`, `BottomNav`, `VerdictCard` y `MealAccordion`, que siguen en `web/src/shared/ui` porque dependen del router, del estado o de tipos de la app; las pantallas importan todos desde `@/shared/ui`.

### Button (`shared/ui/Button.tsx`)
- **Tamaños:** `md` = alto 52 (acciones en línea), `lg` = alto 56 (CTA de pantalla).
- **primary:** píldora, `#9433EA`, texto blanco 15–16/600, sombra CTA. Hover `#581C87`.
- **secondary (antes "ghost"):** fondo blanco, borde `1px line`, texto `#9433EA`. Hover: borde y texto violeta oscuro.
- **soft:** fondo `violet-soft`, texto `#9433EA`, sin borde. Acciones terciarias dentro de cards.
- **dark:** fondo `ink`, texto blanco. Acción destacada no primaria.
- **danger-outline:** fondo blanco, texto `#B23B3B`. Cerrar sesión y eliminar.
- **Disabled:** opacidad 0.4.
- Icono opcional al inicio o al final (`iconPosition="end"`, por ejemplo la flecha de "Continuar").
- Alias deprecados: `ghost` = `secondary`, `accent` = `dark`, `destructive` = `danger-outline`.

### Back pill (`shared/ui/BackButton.tsx`)
Alto 40, píldora blanca, borde `line`, chevron 18 + texto 14/600. Va arriba a la izquierda en toda pantalla de detalle. Acepta `to`, `onClick` o navega hacia atrás.

### Input (`shared/ui/Input.tsx`, `PasswordInput.tsx`)
Alto 52, radio 16, borde `2px #8C8780` y focus `#9433EA`. Label arriba (13/600 `ink-2`) y error debajo (13/500 `#B23B3B`). En error, el borde también pasa a rojo. Variante `compact` (alto 46, label 12) para grillas densas. El buscador de Recetas es una excepción: píldora con borde `1px line` e icono de lupa.

### Card (`shared/ui/Card.tsx`)
Fondo blanco, `1px line`, radio 24, padding 20. Las variantes son **destacada** (`.bg-feature`, texto blanco y `violet-on` para lo secundario) y **soft** (`violet-soft` con borde `violet-mist`).

### SelectableCard (`shared/ui/SelectableCard.tsx`)
Radio 20, padding 16, borde `2px`. Sin seleccionar: blanco con `line`. Seleccionada: `violet-soft` con `#9433EA`. Lleva un icon tile de 44 a la izquierda y un check circular de 26 a la derecha (multi) o un radio de 22 (single).

### Chip / Pill (`shared/ui/Pill.tsx`)
- **Filtro:** alto 38, activo `ink` sobre blanco (`filter` / `filterActive`).
- **Etiqueta de condición:** `violet-soft` + `#581C87`, 12/600.
- **Pill de estado:** usa los colores de estado.
- **Eyebrow pill:** blanco, borde `line`, texto `violet-deep` 12/600 (`eyebrow`). Va arriba del título de cada tab. Variante sólida violeta en superficies Pro (`Header eyebrowTone="primary"`).

### Segmented (`shared/ui/Segmented.tsx`)
Contenedor píldora blanco con borde. El segmento activo es `ink` con texto blanco. Se usa en las tabs historial/manual del sheet del Diario.

### Stepper (`shared/ui/Stepper.tsx`)
Píldora con borde `line`, alto 36: `−` · número (Bricolage 15/700) · `+`. Se usa para la cantidad en "Mi lista".

### Checkbox (`shared/ui/Checkbox.tsx`)
Caja de 24 con radio 8 sobre un `<input type="checkbox">` real (accesible). Sin marcar: borde `line-strong`. Marcado: relleno `#9433EA` + check blanco. Se usa en las listas de compras. Mercado usa un botón propio de 26 con la misma apariencia.

### VerdictCard / ScanResultCard (`shared/ui/VerdictCard.tsx`, `scanner/components/ScanResultCard.tsx`)
Radio 28, sombra destacada, entra con la animación del veredicto. Estructura:
1. **Cabecera** con el fondo del estado: eyebrow (color del estado), nombre del producto (Bricolage 26/800), resumen y, a la derecha, el número grande (Sí/No/Ojo).
2. **Filas por condición activa del usuario:** marca circular de 30 (✓ ! ✕) + condición + detalle. La lógica vive en `scanner/lib/conditionRows.ts` y cruza `user.isCeliaca|isDiabetica|isLactosa` con `triggeredConditions` y `riskLevel`. El detalle es genérico porque el backend no entrega texto por condición.
3. "Lo que encontró la IA": chips con `hiddenIngredients`.
4. Grilla de 4 macros (tiles `cream`, radio 16).
5. Acciones: "Nuevo escaneo" (primary). "Guardar al diario" solo en `VerdictCard`, que hoy no se usa en pantallas.
6. Disclaimer (12, `faint`).

### Captura del escáner (`scanner/components/ScannerEmptyState.tsx`)
Zona de 220px con fondo `violet-soft`, borde punteado `2px violet-line` y esquinas de visor en `#9433EA`. Al centro, un botón circular de cámara de 64 con sombra CTA. Debajo van "Tomar foto" (primary) y "Subir imagen" (secondary) en fila, la línea `.jpg, .png o .webp · máx. 5MB` y la barra de cuota del plan (valores del backend).

### Escaneos recientes (`scanner/components/RecentScans.tsx`)
Lista de la primera página del historial (`useScanHistory`, 10 por página del backend) en un card con divisores `cream-deep`. Cada fila: tile de estado de 40, nombre, fecha (`Hoy · 8:12`, `Ayer · 18:40`) y pill de estado.

### Estado de carga del escáner (`ScannerLoadingState.tsx`)
Placeholder de etiqueta rayada con la línea de barrido y el spinner. Debajo, tres pasos que se activan cada 500 ms: `Leyendo la etiqueta` → `Buscando nombres técnicos y trazas` → `Cruzando con tu perfil`.

### Bottom nav (`shared/ui/BottomNav.tsx`)
Flotante: inset 12px, bottom 22px, alto 70, radio 20, fondo `rgba(250,248,245,.88)` + blur 12, borde `line`, 5 columnas. En el tab activo, el icono va dentro de una píldora `violet-mist` de 48×30 y icono + label se pintan de `#9433EA`; inactivo `muted`. El quinto tab es **Pro** para usuarios gratis y **Mercado** para Pro. En la app nativa (iOS/Android) no hay tab Pro: los usuarios gratis ven 4 columnas. La renderiza el shell (`shared/layout/PhoneFrame.tsx`), no cada pantalla: se ve en toda pantalla con sesión iniciada salvo Perfil y el flujo de auth/onboarding (`shared/layout/bottomNavVisibility.ts`). Toda pantalla que la muestra deja `pb-[120px]` para que el contenido no quede debajo.

### Top bar (`shared/components/AppHeader.tsx`) y Header (`shared/ui/Header.tsx`)
Logo OKroot 22px a la izquierda y avatar de iniciales de 44 (blanco, borde `line`) a la derecha, en el flujo de la página (padding superior 54). El título vive en el contenido: `Header` pinta eyebrow pill + título 40/800.

### ProBanner (`shared/components/ProBanner.tsx`)
Barra `ink` de 44 con radio 16, bajo el top bar. Contiene el texto, una píldora "Ver" violeta y una ✕ para cerrar. Se oculta para usuarios Pro, en /upgrade y /payments, tras cerrarla en la sesión y siempre en la app nativa.

### Offline / SyncStatusBadge (`shared/components/SyncStatusBadge.tsx`)
Banner `ink` con punto `caution-bar` y el texto "Sin conexión. Todo se guarda aquí y se sincroniza solo.", más una píldora con el número de pendientes. Los estados de sincronizando, fallidos (con reintento) y sincronizado usan el mismo contenedor.

### MealAccordion (`shared/ui/MealAccordion.tsx`)
Card de radio 24. La cabecera lleva emoji, nombre (Bricolage 18/700), `kcal/meta` y un chevron que rota 200ms. Cada ítem muestra un punto de estado, nombre, línea de macros (`P 8 g · C 41 g`) y papelera (44). Termina con "Agregar alimento" (soft).

### Sheet (`shared/ui/Sheet.tsx`) y DatePickerModal (`shared/ui/organisms/DatePickerModal.tsx`)
Fondo `cream`, radio superior 16 (`rounded-t-input`), handle de 40×5, overlay `rgba(20,20,20,.35)`. Padding 12/20/34 y gap 16 entre bloques. El título es Bricolage 24/800 y el botón de cerrar un cuadrado redondeado de 40 (`rounded-input`). `DatePickerModal` construye sobre `Sheet` el selector reusable de fechas (con trigger estilo `Input` + icono de calendario en tile `violet-soft`, navegación de mes/año, grilla de calendario con día activo en `primary` y acciones "Hoy" / "Limpiar" / "Aplicar fecha") y reemplaza los `<input type="date">` nativos en Perfil y Diario.

### Modal (`shared/components/UpgradePrompt.tsx`)
Card flotante blanca, radio 28, a 16px de los lados y sobre la nav. Contiene icon tile, título, texto, CTA primary y "Ahora no" como texto. En la app nativa solo informa: texto "Tu cupo se renueva el próximo mes." y un único CTA primary "Entendido".

### Botones de inicio de sesión social (`auth/components/GoogleSignInButton.tsx`, `AppleSignInButton.tsx`)
Botones de ancho completo con el mismo diseño base que `Button size="lg"` (`h-14`, `rounded-input`, `text-body-lg font-semibold`). **Google:** renderiza `Button variant="secondary" size="lg"` con el logo "G" de 18 y "Continuar con Google" tanto en web (con el iframe oficial de Google Identity Services superpuesto de forma transparente para conservar el flujo de credencial ID token) como en la app nativa. **Apple:** solo en la app iOS, encima del de Google; botón negro `#000` con texto blanco, logo de Apple de 16×18 y "Continuar con Apple" (estilo negro de las Human Interface Guidelines de Apple).

### Toast (`shared/ui/Toast.tsx`)
Píldora `ink`, texto 14/500, centrada sobre la nav. Dura 2,2 s. Un solo estilo (la prop `variant` se conserva por compatibilidad).

### Listas con checkbox (Mercado, Lista de compras, Mi lista)
Filas dentro de un card, divididas con `cream-deep`. Marcado: relleno `#9433EA` + check blanco, y el texto tachado en `line-strong`.

### Gráficos (Insights)
Barras de radio 10: en meta `#9433EA`, sobre la meta `#B8863A`, hoy `violet-mist` con borde violeta. La línea de meta es punteada, `1.5px violet-line`. En carga glucémica: baja `#047857`, media `#B8863A`, alta `#B23B3B`.

---

## 9. Patrones de pantalla

| Tipo | Estructura |
|---|---|
| **Tab principal** (Escáner, Diario, Recetas, Insights, Pro/Mercado, Historial, Pagos) | Top bar → (offline) → (ProBanner) → eyebrow pill + título 40 → contenido → nav flotante |
| **Detalle** (Receta, Detalle de escaneo, Lista de compras, Mi lista, Subir CSV) | Back pill → título 34–36 → contenido → nav flotante |
| **Perfil** | Back pill → título 34–36 → contenido. Sin nav |
| **Auth** (Login, Registro, Recuperar, Confirmar correo) | Logo o back pill → título 42 + subtítulo → formulario → CTA 56 → footer microcopy |
| **Onboarding** | Back pill + "Paso N de 4" → barra de progreso con gradiente → pregunta 36 → opciones → CTA fijo abajo |
| **Resultado de sistema** (Pago OK/Error, Correo enviado, Correo confirmado, 404) | Círculo de estado de 72–80 → título 40 → texto de 30ch → 1 CTA primary + 1 secondary |

---

## 10. Mapa de pantallas → código

| Pantalla | Ruta | Archivo |
|---|---|---|
| Login | `/login` | `features/auth/pages/LoginPage.tsx` |
| Registro | `/register` | `features/auth/pages/RegisterPage.tsx` |
| Recuperar contraseña | `/reset-password` | `features/auth/pages/ResetPasswordPage.tsx` |
| Confirmar correo | `/confirm-email` | `features/auth/pages/ConfirmEmailPage.tsx` |
| Crear contraseña (obligatoria para cuentas Google/Apple sin contraseña) | `/set-password` | `features/auth/pages/SetPasswordPage.tsx` |
| Onboarding (4 pasos) | `/onboarding` | `features/auth/pages/OnboardingPage.tsx` |
| Perfil (+ sheet "Eliminar cuenta") | `/profile` | `features/auth/pages/ProfilePage.tsx`, `components/DeleteAccountSection.tsx` |
| Escáner (idle / carga / resultado / límite) | `/scanner` | `features/scanner/pages/ScannerPage.tsx` + `components/*` |
| Historial | `/scanner/history` | `features/scanner/pages/ScanHistoryPage.tsx` |
| Detalle de escaneo | `/scanner/history/:id` | `features/scanner/pages/ScanDetailPage.tsx` |
| Diario + sheet (historial/manual) | `/diary` | `features/diary/pages/DiarioPage.tsx`, `components/AddFoodSheet.tsx` |
| Recetas | `/recipes` | `features/recipes/pages/RecetasPage.tsx` |
| Detalle de receta | `/recipes/:id` | `features/recipes/pages/RecetaDetailPage.tsx` |
| Lista de compras (favoritas) | `/recipes/shopping-list` | `features/shopping/pages/ShoppingListPage.tsx` |
| Mi lista | `/shopping-list` | `features/shopping/pages/ShoppingList.tsx` |
| Subir CSV | `/shopping-list/upload` | `features/shopping/pages/ShoppingListUpload.tsx` |
| Insights | `/insights` | `features/insights/pages/InsightsPage.tsx` + widgets |
| Mercado (Pro) | `/market` | `features/market/pages/MercadoPage.tsx` |
| Pro / Upgrade | `/upgrade` | `features/payments/pages/Upgrade.tsx`, `components/PricingCards.tsx` |
| Pago exitoso | `/payments/success` | `features/payments/pages/PaymentSuccess.tsx`; muestra la navegación inferior con sesión iniciada |
| Pago fallido | `/payments/error` | `features/payments/pages/PaymentError.tsx` |
| 404 | `*` | `shared/pages/NotFoundPage.tsx` |

Fuera del alcance del rediseño: `/terms` y `/privacy`. Solo heredan tokens y tipografía.

---

## 11. Migración desde Root v1.0

1. Bloque `@theme` de `src/styles/globals.css` reemplazado por los tokens de `docs/design-system/theme.css` (con alias legados, ver §3). Estado: **hecho**.
2. Fuentes autoalojadas (Bricolage `400..800`, Jakarta `400..800`). Estado: **hecho**.
3. Find & replace de tokens: `--color-violet` → `--color-primary`, `--color-deep` → `--color-ink`/`--color-accent`, `--color-lavender` → `--color-violet-soft`, `border-hairline` → `border` 1px `--color-line`. Estado: **hecho**.
4. `Header.tsx` oscuro eliminado a favor del top bar + `Header` de contenido. Estado: **hecho**.
5. Copy de `vos` a `tú` y `Root` → `OKroot`. Estado: **hecho en las pantallas migradas**. Revisar `Terms`/`Privacy`.
6. Marcar `.claude/skills/root-design/` como obsoleto. Estado: **hecho**.
7. Quitar los alias legados de `globals.css`. Estado: **hecho**.

---

## 12. Cómo mantener este documento

- Todo cambio visual en la app se refleja aquí **en el mismo PR**.
- Todo componente nuevo se agrega a §8 con su archivo y variantes.
- Toda pantalla nueva se agrega a §10.
- El historial de cambios va en §13 y las desviaciones frente al prototipo en §14.

## 13. Historial

| Versión | Fecha | Cambio |
|---|---|---|
| 2.0 | 2026-11-27 | Reorganización de `src/shared/ui/` en `atoms/`, `molecules/` y `organisms/` (manteniendo el barrel `index.ts`), organismo `BarChart` compartido para `WeeklyChart` y `GlycemicWidget`, unificación de estilos de veredicto en `shared/lib/verdictTheme.ts`, migración de `UpgradePrompt` sobre `Sheet` y eliminación de alias/tokens legados de Root v1.0 |
| 2.0 | 2026-11-17 | Pantalla "Crea tu contraseña." (layout de login: BrandMark, título auth, dos `PasswordInput`, CTA lg con flecha, "Cerrar sesión" ghost). Perfil: botón `danger-outline` "Eliminar cuenta" bajo "Cerrar sesión", que abre un `Sheet` con lo que se borra, los 30 días de gracia, la renovación de Pro, contraseña y CTA `danger-outline`. Login: `Alert` info con la fecha de eliminación |
| 2.0 | 2026-11-17 | App nativa (Capacitor): botón "Continuar con Apple" en iOS, botón propio de Google en la app, sin tab Pro, sin ProBanner, modal de límite sin CTA de compra y footer de login sin "Sin App Store" |
| 2.0 | 2026-09-30 | Bottom nav siempre visible con sesión iniciada (también en detalles, Términos, Privacidad y 404), salvo Perfil y auth/onboarding. Se mueve de `MainLayout` a `PhoneFrame` (#60) |
| 2.0 | 2026-09-30 | Implementación en código: tokens, átomos, moléculas, layout y todas las pantallas. Se agregan `Checkbox`, `Segmented`, `Stepper`, `Input compact`, `Button size`, `Header eyebrowTone`, `RecentScans` y `conditionRows` |
| 2.0 | 2026-09-29 | Rediseño con la marca de okroot.co: violeta `#9433EA`, tuteo, nav flotante, veredicto por condición, todas las rutas de `okroot-front@dev` |
| 1.0 | 2026-05 | Root Design System (violeta `#7B4FD8`, voz rioplatense) |

## 14. Desviaciones respecto al prototipo

Por regla, la migración es solo de UI: no cambia lógica, hooks ni integraciones. Estas diferencias con `OKroot App.dc.html` existen por eso o porque el backend no respalda el dato.

- **Planes y pagos:** sin selector Mensual/Anual (solo hay plan mensual), sin "7 días gratis · sin tarjeta" ni "Probar Pro 7 días" (no hay prueba). Un solo botón de pago, directo a Stripe (MercadoPago se retiró).
- **Cuota del escáner:** muestra el límite mensual del backend, no "N de 10 hoy".
- **Filas por condición:** el detalle es genérico ("Contiene ingredientes que no te convienen", "Sin problemas detectados"); el backend no entrega texto por condición.
- **Insights:** el gráfico usa solo calorías (sin línea de proteína) y se mantienen las 6 tarjetas de datos del backend; no hay tarjeta de escaneos.
- **Diario:** se conservan el selector de fecha ("Otra fecha"), los campos de piel y notas, y los resúmenes semanales de glucosa, aunque el diseño no los muestra. El card de calorías ya no cambia de color al superar la meta.
- **Recetas:** "Bajo IG" y "Favoritos" pasaron a chips; se conservan Dificultad, Tiempo, Proteína y "Solo locales" en "Más filtros". Sin botón "Ver receta completa" (se abre desde la imagen o el título).
- **Mercado:** sin chips de categoría al agregar (la API solo recibe el nombre).
- **Mi lista:** la cantidad usa `Stepper` de ±1 (antes admitía decimales).
- **Auth:** sin "Reenviar enlace" en "Revisa tu correo." (implicaría una llamada nueva a la API).
- **Perfil:** se conservan Objetivo, Datos físicos (con toggles de unidad), Nivel de actividad y "Guardar cambios".
- **Historial:** el contador de "Escáner · N" es el de escaneos cargados.
- **Resultado del escáner:** sin "Guardar al diario" (no existía antes en la pantalla).
- **App nativa:** Pro se vende solo en la web. En iOS/Android no se muestran precios, checkout ni llamados a mejorar (tab Pro, ProBanner, botón "Mejorar a Pro" del escáner y CTA del modal de límite); `/upgrade` y `/payments/*` redirigen a `/scanner`.
