// OKroot landing — waitlist form backend (Vercel Function, served at /api/lead)
// Flow: validate + normalize -> store in the shared Supabase table public.leads
// (product 'okroot').
// Zero npm dependencies: the insert is a plain fetch() against Supabase REST.
// Only POST is exported, so Vercel answers 405 to any other method. Vercel
// deploys every file in api/ as a Function next to the static Astro build,
// with no adapter.
//
// public.leads is one table shared by the TerraCore, OKroot and Lúmina W
// landings, in the production Supabase project only (DDL: supabase/leads.sql,
// byte-identical in the three repos). This function sets `product` and
// `consent_at` itself and never reads them from the request. It stores only
// name, email, consent and the form's page path: no health data (the form
// does not ask for it), no IP and no user agent.
//
// Storage runs only when VERCEL_ENV is 'production'. Preview (stg) and local
// runs have no database: they validate the payload and answer 503
// storage_disabled, even if the Supabase variables are present by mistake.
//
// Required env vars, Vercel Production only (Settings > Environment Variables):
//   SUPABASE_URL                 https://<project>.supabase.co
//   SUPABASE_SERVICE_ROLE_KEY    service_role key (server-only, never expose)

const PRODUCT = "okroot";

const MAX_NAME_LEN = 200;
const MAX_EMAIL_LEN = 254;
const MAX_SOURCE_LEN = 200;
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
// A site path such as "/" or "/recetas/"; anything else is dropped.
const SOURCE_RE = /^\/[A-Za-z0-9\-._~/]*$/;
// PostgreSQL unique_violation, reported by PostgREST with HTTP 409.
const UNIQUE_VIOLATION = "23505";

const json = (status: number, body: unknown) =>
  new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });

const normalizeEmail = (email: string) => email.trim().toLowerCase();

const cleanPath = (value: unknown): string | null =>
  typeof value === "string" &&
  value.length <= MAX_SOURCE_LEN &&
  SOURCE_RE.test(value)
    ? value
    : null;

// `source` is the page path the form was sent from. The browser's same-origin
// Referer wins over the path the page script reports.
const deriveSource = (req: Request, reported: unknown): string | null => {
  const referer = req.headers.get("referer");
  if (referer) {
    try {
      const ref = new URL(referer);
      if (ref.host === new URL(req.url).host) {
        const path = cleanPath(ref.pathname);
        if (path) return path;
      }
    } catch {
      // Malformed Referer or request URL: fall back to the reported path.
    }
  }
  return cleanPath(reported);
};

export async function POST(req: Request): Promise<Response> {
  let raw: Record<string, unknown>;
  try {
    raw = await req.json();
  } catch {
    return json(400, { error: "invalid_json" });
  }
  if (!raw || typeof raw !== "object" || Array.isArray(raw)) {
    return json(400, { error: "invalid_json" });
  }

  // Honeypot: real users never fill this hidden field. Pretend success so
  // bots get no signal, but store nothing.
  if (typeof raw.website === "string" && raw.website.trim() !== "") {
    return json(200, { ok: true });
  }

  const name = typeof raw.name === "string" ? raw.name.trim() : "";
  if (!name) return json(422, { error: "missing_field", field: "name" });
  if (name.length > MAX_NAME_LEN) {
    return json(422, { error: "too_long", field: "name" });
  }

  const email =
    typeof raw.email === "string" ? normalizeEmail(raw.email) : "";
  if (!email) return json(422, { error: "missing_field", field: "email" });
  if (email.length > MAX_EMAIL_LEN || !EMAIL_RE.test(email)) {
    return json(422, { error: "invalid_email", field: "email" });
  }

  // Only an explicit JSON `true` counts: the checkbox is required in the form.
  if (raw.consent !== true) {
    return json(422, { error: "consent_required", field: "consent" });
  }

  // Whitelisted columns only: anything else in the request (for example an
  // old `conditions` field) is ignored and never stored.
  const row = {
    product: PRODUCT,
    email,
    name,
    consent_at: new Date().toISOString(),
    source: deriveSource(req, raw.source),
  };

  // STG (Vercel Preview) and local runs have no database for now.
  if (process.env.VERCEL_ENV !== "production") {
    console.warn("lead: storage disabled outside production, nothing stored");
    return json(503, { error: "storage_disabled" });
  }

  const SUPABASE_URL = process.env.SUPABASE_URL;
  const SERVICE_KEY = process.env.SUPABASE_SERVICE_ROLE_KEY;
  if (!SUPABASE_URL || !SERVICE_KEY) {
    console.error("lead: missing Supabase env vars");
    return json(500, { error: "server_misconfigured" });
  }

  // Persist. A repeat of the same (product, email) keeps the first row and
  // answers ok with duplicate: true ("you're already in"); any other storage
  // error fails the request, so the form never shows success for a lost row.
  try {
    const res = await fetch(`${SUPABASE_URL}/rest/v1/leads`, {
      method: "POST",
      headers: {
        apikey: SERVICE_KEY,
        Authorization: `Bearer ${SERVICE_KEY}`,
        "Content-Type": "application/json",
        Prefer: "return=minimal",
      },
      body: JSON.stringify(row),
    });
    if (res.ok) return json(200, { ok: true });

    const code = await res
      .json()
      .then((b: { code?: unknown } | null) =>
        typeof b?.code === "string" ? b.code : null,
      )
      .catch(() => null);
    if (res.status === 409 && code === UNIQUE_VIOLATION) {
      console.warn("lead: duplicate (product, email), kept the existing row");
      return json(200, { ok: true, duplicate: true });
    }
    // Status and Postgres code only: the error body can echo the row.
    console.error("lead: supabase insert failed", res.status, code);
    return json(502, { error: "storage_failed" });
  } catch (err) {
    console.error("lead: supabase request error", err);
    return json(502, { error: "storage_failed" });
  }
}
