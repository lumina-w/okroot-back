# OKRoot — Landing

Landing page de **Root** (marca OKRoot), la app de nutrición personalizada para
celíacos, diabéticos e intolerantes a la lactosa.

## Stack

- Astro 5 (sitio estático, routing por archivos en `src/pages/`)
- Navegación con View Transitions (`<ClientRouter />`), mejora progresiva sobre HTML real
- TypeScript
- Tailwind CSS v4 (config CSS-first con `@theme`, vía `@tailwindcss/vite`)
- Iconos inline en build con `astro-icon` + `@iconify-json/lucide`
- Sitemap auto-generado con `@astrojs/sitemap`
- Animaciones en CSS puro (sin dependencias de animación)
- Waitlist vía `/api/lead` (Vercel Function en `api/lead.ts`) que guarda en la
  tabla compartida `public.leads` de Supabase (producción) con la llave
  service_role, solo del lado del servidor
- Analítica GA4 con consentimiento (banner de cookies), nunca carga por defecto

## Desarrollo

```bash
npm install
npm run dev       # http://localhost:4321
npm run build     # build estático a dist/
npm run preview   # sirve el build de producción
npm run lint      # astro check (type-check)
```

## Variables de entorno

Copia `.env.example` a `.env` y rellena:

```bash
SUPABASE_URL=https://TU-PROYECTO.supabase.co   # solo servidor, solo Production
SUPABASE_SERVICE_ROLE_KEY=sb_secret_xxx         # solo servidor, solo Production
PUBLIC_GA_ID=G-XXXXXXXXXX   # opcional: GA4. Sin esto no carga analítica.
```

Astro solo expone al cliente las variables con prefijo `PUBLIC_`. Las de
Supabase no lo llevan: las lee solo `api/lead.ts` en el servidor. El form de
waitlist pide nombre, correo y una casilla obligatoria de consentimiento; no
pide ni guarda datos de salud. La función guarda en `public.leads` (tabla
compartida con las landings de TerraCore y Lúmina W, `product = 'okroot'`,
email normalizado a minúsculas, un registro por email) y solo en producción
(`VERCEL_ENV=production`): en local y en stg responde 503 y no guarda nada. Sin
las variables de Supabase, producción responde 500 y el form muestra error.
`PUBLIC_GA_ID` es opcional: si no está, no se carga ningún script de analítica
(y aun con él, GA4 solo arranca tras aceptar el banner de cookies). La tabla se
crea ejecutando `supabase/leads.sql` (idéntico en los tres repos) en el
proyecto de Supabase de producción; tiene RLS sin políticas, así que nadie
puede leerla ni escribirla con la llave pública.

## Deploy (Vercel)

Vercel usa el preset de Astro y `vercel.json` ya está configurado:

- Build con `npm run build`, publicado desde `dist/`; el sitio vive en la raíz
  del dominio (`okroot.co`, `site` en `astro.config.mjs`). Node sale de
  `engines` en `package.json`.
- Sin SPA fallback: Astro genera un HTML real por ruta y Vercel sirve
  `404.html` para rutas desconocidas.
- Security headers (CSP, HSTS, X-Frame-Options, etc.). El navegador no
  habla con Supabase: el form solo llama a `/api/lead` (mismo origen).
- `api/lead.ts` se despliega como Vercel Function junto al build estático; no
  corre con `npm run dev` (usa `npx vercel dev`).

Importa el repo en Vercel (Add New → Project). **Define `SUPABASE_URL` y
`SUPABASE_SERVICE_ROLE_KEY` en los env vars de Vercel, solo para Production**,
antes del deploy. No las definas en Preview: stg no tiene base de datos.

## Pendientes

- **Fuente única de verdad para recetas (`okroot-back` + `okroot-page`):**
  - Reemplazar los `.md` locales (`src/content/recetas/*.md`) consumiendo en **build-time** (`astro build` en [content.config.ts](src/content.config.ts)) el endpoint público de solo lectura de `okroot-back` (`GET /api/recipes/public/`).
  - Todas las recetas deben estar libres de gluten, lactosa y azúcar añadida.
  - **App (`okroot-front`):** filtra las recetas según la condición del usuario (`is_celiaca`, `is_diabetica`, `is_lactosa`).
  - **Landing (`okroot-page`):** muestra las recetas agrupadas únicamente por tipo (`Desayuno`, `Almuerzo`, `Cena`, `Snack`, `Postre`, `Bebida`), sin filtrar por condición.
- Mockups de recetas / dashboard usan datos de muestra (marcados con `TODO`).
- Textos legales (`src/pages/privacidad.astro`, `terminos.astro`,
  `habeas-data.astro`, `cookies.astro`) son preliminares.
- Update `supabase/leads.sql` to match the live `public.leads` schema. On
  2026-11-08 the migration `wavival_quote_leads` (source: wavival.dev,
  `supabase/migrations/20261108120000_wavival_quote_leads.sql`) was applied
  to the shared Supabase project `db-luminaw-terracore-okroot-pages`, so the
  copy in this repo no longer describes the real table. What changed:
  - `leads_product_check` now accepts `'terracore'`, `'okroot'`, `'luminaw'`
    and `'wavival'`.
  - The `leads_product_email_key` constraint (UNIQUE on `product, email`) was
    replaced by the partial unique index `leads_product_email_unique_idx` on
    `(product, email) where product <> 'wavival'`. Nothing changes for this
    product: a repeated email still returns 409 from the Postgres error code
    `23505`.
  - New columns: `services text[]`, `country text` (check: ISO-2 code),
    `geo_country text`, `budget_range text`, `currency text` (check: `COP` or
    `USD`), `how_found text`, `preferred_channel text`, `timeline text`,
    `status text not null default 'new'` (check: `new`, `contacted`,
    `qualified`, `proposal`, `won`, `lost`), `contacted_at timestamptz`,
    `notes text`.
  - New indexes: `leads_product_created_at_idx` and `leads_product_status_idx`.
  - RLS stays enabled with no policies, and the grants to `anon` and
    `authenticated` stay revoked.
  - Pending: rewrite `supabase/leads.sql` so it reflects the real schema. The
    file is byte-identical in terracore-page, okroot-page and luminaw-page, so
    update the three copies in the same task. No change to the form or API
    code.

### Pendiente: catálogo central de producto

- Consumir en ejecución precios, planes, límites y funcionalidades públicas de OKroot desde la API central para reflejar cambios sin redesplegar. Definir caché, vencimiento, recuperación ante caídas y comprobación de que la oferta coincide con el checkout; no publicar funciones aún no disponibles.
