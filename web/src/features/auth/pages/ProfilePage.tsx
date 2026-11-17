import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Plus, X } from "lucide-react";

import { Alert, BackButton, Button, Input, SelectableCard } from "@/shared/ui";
import { useAuth } from "@/features/auth/hooks/useAuth";
import { useTriggers } from "@/features/auth/hooks/useTriggers";
import { DeleteAccountSection } from "@/features/auth/components/DeleteAccountSection";
import { useAuthStore } from "@/features/auth/stores/auth";
import { usePageTitle } from "@/shared/lib/usePageTitle";
import { isApiError } from "@/shared/api";
import { authApi } from "@/features/auth/api/authApi";
import { conditionsFromUser } from "@/features/auth/mappers/userMapper";
import { FIT_GOAL_MAP, ACTIVITY_LEVEL_MAP } from "@/shared/lib/constants";
import type { TriggerCondition } from "@/features/auth/types/auth";
import type { Condition } from "@/shared/types";

const CONDITIONS: { id: Condition; label: string }[] = [
  { id: "celiaca", label: "Celiaquía" },
  { id: "diabetica", label: "Diabetes" },
  { id: "lactosa", label: "Lactosa" },
];

// Backend codes (labels from constants — single source of truth).
const FIT_GOAL_OPTIONS: { code: string; subtitle: string }[] = [
  { code: "reduce_fat", subtitle: "Déficit calórico moderado" },
  { code: "build_muscle", subtitle: "Superávit + alto en proteína" },
  { code: "maintain", subtitle: "Macros balanceados" },
  { code: "none", subtitle: "Sin objetivo numérico" },
];

const ACTIVITY_OPTIONS = [
  "sedentary",
  "light",
  "moderate",
  "active",
  "very_active",
] as const;

type WeightUnit = "kg" | "lb";
type HeightUnit = "cm" | "m";
const LB_PER_KG = 2.20462;
const round1 = (n: number) => Math.round(n * 10) / 10;

function convertWeight(v: string, from: WeightUnit, to: WeightUnit): string {
  if (!v || from === to) return v;
  const n = Number(v);
  if (Number.isNaN(n)) return v;
  const kg = from === "lb" ? n / LB_PER_KG : n;
  return String(round1(to === "lb" ? kg * LB_PER_KG : kg));
}

function convertHeight(v: string, from: HeightUnit, to: HeightUnit): string {
  if (!v || from === to) return v;
  const n = Number(v);
  if (Number.isNaN(n)) return v;
  const cm = from === "m" ? n * 100 : n;
  return String(to === "m" ? round1(cm / 100) : Math.round(cm));
}

function UnitToggle({
  value,
  options,
  onChange,
  label,
}: {
  value: string;
  options: readonly string[];
  onChange: (v: string) => void;
  label: string;
}) {
  return (
    <div
      role="group"
      aria-label={label}
      className="flex h-[52px] shrink-0 items-center rounded-full border border-line bg-white p-1"
    >
      {options.map((o) => (
        <button
          key={o}
          type="button"
          aria-pressed={value === o}
          onClick={() => onChange(o)}
          className={[
            "h-full rounded-full px-3.5 font-sans text-body-sm font-semibold transition-colors duration-150",
            "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary",
            value === o ? "bg-ink text-white" : "bg-transparent text-ink",
          ].join(" ")}
        >
          {o}
        </button>
      ))}
    </div>
  );
}

const CHIP_BASE =
  "rounded-full border-2 px-4 font-sans text-body-sm font-semibold transition-colors duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary";
const CHIP_ON = "border-primary bg-violet-soft text-accent";
const CHIP_OFF = "border-line bg-white text-ink";
const CARD = "flex flex-col gap-3 rounded-card border border-line bg-white p-5";
const CARD_TITLE = "m-0 font-display text-card font-bold text-ink";

export default function ProfilePage() {
  usePageTitle("Mi perfil");
  const navigate = useNavigate();
  const user = useAuthStore((s) => s.user);
  const setUser = useAuthStore((s) => s.setUser);
  const { logout } = useAuth();
  const {
    triggers,
    add: addTrigger,
    remove: removeTrigger,
    isAdding: isAddingTrigger,
    isRemoving: isRemovingTrigger,
    error: triggerError,
  } = useTriggers();

  const [triggerFormOpen, setTriggerFormOpen] = useState(false);
  const [triggerName, setTriggerName] = useState("");
  const [triggerCondition, setTriggerCondition] =
    useState<TriggerCondition>("celiac");

  const handleAddTrigger = async () => {
    if (!triggerName.trim()) return;
    try {
      await addTrigger({
        ingredientName: triggerName.trim(),
        condition: triggerCondition,
      });
      setTriggerName("");
      setTriggerCondition("celiac");
      setTriggerFormOpen(false);
    } catch {
      /* surfaced via hook error */
    }
  };

  const triggerConditionLabel = (c: TriggerCondition): string => {
    if (c === "celiac") return "Celiaquía";
    if (c === "lactose") return "Intolerancia a la lactosa";
    if (c === "diabetes") return "Diabetes";
    return "Personalizado";
  };

  // Read the canonical (camelCase) profile that /auth/me/ populates.
  const [conditions, setConditions] = useState<Condition[]>(
    user ? conditionsFromUser(user) : [],
  );
  const [fitGoal, setFitGoal] = useState<string>(user?.fitGoal ?? "none");
  const [age, setAge] = useState(String(user?.age ?? ""));
  const [weightUnit, setWeightUnitState] = useState<WeightUnit>("kg");
  const [heightUnit, setHeightUnitState] = useState<HeightUnit>("cm");
  const [weight, setWeight] = useState(String(user?.weightKg ?? ""));
  const [height, setHeight] = useState(String(user?.heightCm ?? ""));
  const [activity, setActivity] = useState<string>(
    user?.activityLevel ?? "sedentary",
  );
  const [saved, setSaved] = useState(false);
  const [saving, setSaving] = useState(false);
  const [saveError, setSaveError] = useState<string | null>(null);

  useEffect(() => {
    if (!saved) return;
    const timer = setTimeout(() => setSaved(false), 2500);
    return () => clearTimeout(timer);
  }, [saved]);

  // /auth/me/ can resolve AFTER mount (boot refetch). Fill the form once the
  // canonical profile arrives — otherwise fields stay empty and a save would
  // overwrite the backend with nulls.
  const hydratedRef = useRef(false);
  useEffect(() => {
    if (!user || hydratedRef.current) return;
    hydratedRef.current = true;
    setConditions(conditionsFromUser(user));
    setFitGoal(user.fitGoal ?? "none");
    setAge(String(user.age ?? ""));
    setWeight(String(user.weightKg ?? ""));
    setHeight(String(user.heightCm ?? ""));
    setActivity(user.activityLevel ?? "sedentary");
  }, [user]);

  const setWeightUnit = (u: string) => {
    if (u === weightUnit) return;
    setWeight((w) => convertWeight(w, weightUnit, u as WeightUnit));
    setWeightUnitState(u as WeightUnit);
    setSaved(false);
  };
  const setHeightUnit = (u: string) => {
    if (u === heightUnit) return;
    setHeight((h) => convertHeight(h, heightUnit, u as HeightUnit));
    setHeightUnitState(u as HeightUnit);
    setSaved(false);
  };

  const toggleCondition = (id: Condition) => {
    setConditions((c) =>
      c.includes(id) ? c.filter((x) => x !== id) : [...c, id],
    );
    setSaved(false);
  };

  const handleSave = async () => {
    setSaving(true);
    setSaveError(null);
    const w = Number(weight);
    const h = Number(height);
    try {
      const updated = await authApi.updateProfile({
        is_celiaca: conditions.includes("celiaca"),
        is_diabetica: conditions.includes("diabetica"),
        is_lactosa: conditions.includes("lactosa"),
        fit_goal: fitGoal,
        age: Number(age) || null,
        weight_kg: weight
          ? round1(weightUnit === "lb" ? w / LB_PER_KG : w)
          : null,
        height_cm: height ? Math.round(heightUnit === "m" ? h * 100 : h) : null,
        activity_level: activity,
      });
      setUser(updated);
      setSaved(true);
    } catch (err) {
      setSaveError(
        isApiError(err) ? err.message : "No se pudieron guardar los cambios.",
      );
    } finally {
      setSaving(false);
    }
  };

  const handleSignOut = async () => {
    await logout();
    navigate("/login", { replace: true });
  };

  const avatarInitial = (user?.name ?? "A")
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((p) => p[0]?.toUpperCase() ?? "")
    .join("");

  // Enable "Guardar cambios" only when the form differs from the canonical
  // profile. Weight/height are normalized to kg/cm (the stored unit) so a
  // unit toggle alone doesn't count as a change.
  const sameConditions = (a: Condition[], b: Condition[]) =>
    a.length === b.length && a.every((x) => b.includes(x));
  const curWeightKg = weight
    ? round1(weightUnit === "lb" ? Number(weight) / LB_PER_KG : Number(weight))
    : null;
  const curHeightCm = height
    ? Math.round(heightUnit === "m" ? Number(height) * 100 : Number(height))
    : null;
  const curAge = Number(age) || null;
  const isDirty = Boolean(
    user &&
    (!sameConditions(conditions, conditionsFromUser(user)) ||
      fitGoal !== (user.fitGoal ?? "none") ||
      curAge !== (user.age ?? null) ||
      curWeightKg !== (user.weightKg ?? null) ||
      curHeightCm !== (user.heightCm ?? null) ||
      activity !== (user.activityLevel ?? "sedentary")),
  );

  return (
    <div className="screen min-h-dvh pb-10">
      <div className="flex flex-col gap-[18px] px-5 pt-14">
        <BackButton label="Volver" className="self-start" />

        <div className="flex items-center gap-4">
          <span
            className="grid h-[72px] w-[72px] shrink-0 place-items-center rounded-full bg-feature font-display text-[26px] font-extrabold tracking-[-0.03em] text-white"
            aria-hidden="true"
          >
            {avatarInitial || "A"}
          </span>
          <div className="flex min-w-0 flex-col gap-0.5">
            <h1 className="m-0 truncate font-display text-[28px] font-extrabold tracking-[-0.04em] text-ink">
              {user?.name ?? "Ana"}
            </h1>
            <span className="truncate font-sans text-body-sm text-muted">
              {user?.email} · {user?.isPro ? "Plan Pro" : "Plan gratuito"}
            </span>
          </div>
        </div>

        <section aria-labelledby="profile-conditions" className={CARD}>
          <h2 id="profile-conditions" className={CARD_TITLE}>
            Mis condiciones
          </h2>
          <div
            role="group"
            aria-label="Condiciones alimentarias"
            className="flex flex-wrap gap-2"
          >
            {CONDITIONS.map(({ id, label }) => {
              const active = conditions.includes(id);
              return (
                <button
                  key={id}
                  type="button"
                  aria-pressed={active}
                  onClick={() => toggleCondition(id)}
                  className={`h-10 ${CHIP_BASE} ${active ? CHIP_ON : CHIP_OFF}`}
                >
                  {label}
                </button>
              );
            })}
          </div>
          <span className="font-sans text-label text-muted">
            Cada escaneo cruza las que tengas activas.
          </span>
        </section>

        <section aria-labelledby="profile-triggers" className={CARD}>
          <h2 id="profile-triggers" className={CARD_TITLE}>
            Ingredientes que evito
          </h2>

          {triggerError && (
            <Alert variant="destructive">
              {triggerError.fields
                ? Object.entries(triggerError.fields)
                    .map(([field, msgs]) => `${field}: ${msgs.join(", ")}`)
                    .join(" · ")
                : triggerError.message}
            </Alert>
          )}

          {triggers.length > 0 ? (
            <ul className="m-0 flex list-none flex-wrap gap-2 p-0">
              {triggers.map((t) => (
                <li
                  key={t.id}
                  title={triggerConditionLabel(t.condition)}
                  className="inline-flex h-[38px] items-center gap-1.5 rounded-full bg-violet-soft pl-3.5 pr-2 font-sans text-body-sm font-semibold text-accent"
                >
                  {t.ingredientName}
                  <button
                    type="button"
                    onClick={() => void removeTrigger(t.id)}
                    disabled={isRemovingTrigger}
                    aria-label={`Eliminar ${t.ingredientName}`}
                    className="grid h-[26px] w-[26px] place-items-center rounded-full bg-white text-accent focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary disabled:opacity-50"
                  >
                    <X size={14} strokeWidth={2} aria-hidden="true" />
                  </button>
                </li>
              ))}
            </ul>
          ) : (
            <p className="m-0 font-sans text-label text-muted">
              Sin ingredientes registrados.
            </p>
          )}

          {triggerFormOpen ? (
            <div className="flex flex-col gap-2.5">
              <Input
                aria-label="Ingrediente"
                placeholder="Agregar ingrediente"
                value={triggerName}
                onChange={(e) => setTriggerName(e.target.value)}
                autoComplete="off"
              />
              <label className="flex flex-col gap-1.5">
                <span className="font-sans text-label font-semibold text-ink-2">
                  Motivo
                </span>
                <select
                  value={triggerCondition}
                  onChange={(e) =>
                    setTriggerCondition(e.target.value as TriggerCondition)
                  }
                  className="h-12 w-full rounded-input border-2 border-line-strong bg-white px-3 font-sans text-body text-ink outline-none transition-[border-color] duration-150 focus:border-primary"
                >
                  <option value="celiac">Celiaquía</option>
                  <option value="lactose">Intolerancia a la lactosa</option>
                  <option value="diabetes">Diabetes</option>
                </select>
              </label>
              <div className="flex gap-2">
                <Button
                  onClick={handleAddTrigger}
                  disabled={!triggerName.trim() || isAddingTrigger}
                  className="flex-1"
                >
                  {isAddingTrigger ? "Agregando…" : "Agregar"}
                </Button>
                <Button
                  variant="secondary"
                  onClick={() => setTriggerFormOpen(false)}
                  fullWidth={false}
                  className="flex-1"
                >
                  Cancelar
                </Button>
              </div>
            </div>
          ) : (
            <button
              type="button"
              onClick={() => setTriggerFormOpen(true)}
              className="flex h-12 items-center justify-center gap-1.5 rounded-full bg-violet-soft font-sans text-body font-semibold text-primary transition-colors duration-150 hover:text-accent focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
              aria-label="Agregar ingrediente a evitar"
            >
              <Plus size={16} strokeWidth={2} aria-hidden="true" />
              Agregar ingrediente
            </button>
          )}
        </section>

        <section
          aria-labelledby="profile-goal"
          className="flex flex-col gap-2.5"
        >
          <h2
            id="profile-goal"
            className="m-0 font-display text-section font-extrabold text-ink"
          >
            Objetivo
          </h2>
          <div
            role="radiogroup"
            aria-label="Objetivo nutricional"
            className="flex flex-col gap-2.5"
          >
            {FIT_GOAL_OPTIONS.map(({ code, subtitle }) => (
              <SelectableCard
                key={code}
                selected={fitGoal === code}
                onClick={() => {
                  setFitGoal(code);
                  setSaved(false);
                }}
                title={FIT_GOAL_MAP[code] ?? code}
                subtitle={subtitle}
                role="radio"
              />
            ))}
          </div>
        </section>

        <section aria-labelledby="profile-data" className={CARD}>
          <h2 id="profile-data" className={CARD_TITLE}>
            Datos físicos
          </h2>
          <Input
            label="Edad"
            type="number"
            inputMode="numeric"
            min={10}
            max={120}
            value={age}
            onChange={(e) => {
              setAge(e.target.value);
              setSaved(false);
            }}
            suffix="años"
            placeholder="28"
          />

          <div className="flex flex-col gap-1.5">
            <label
              className="font-sans text-label font-semibold text-ink-2"
              htmlFor="profile-weight"
            >
              Peso
            </label>
            <div className="flex items-center gap-2">
              <div className="flex-1">
                <Input
                  id="profile-weight"
                  type="number"
                  inputMode="decimal"
                  min={0}
                  value={weight}
                  onChange={(e) => {
                    setWeight(e.target.value);
                    setSaved(false);
                  }}
                  placeholder={weightUnit === "kg" ? "62" : "137"}
                />
              </div>
              <UnitToggle
                value={weightUnit}
                options={["kg", "lb"]}
                onChange={setWeightUnit}
                label="Unidad de peso"
              />
            </div>
          </div>

          <div className="flex flex-col gap-1.5">
            <label
              className="font-sans text-label font-semibold text-ink-2"
              htmlFor="profile-height"
            >
              Altura
            </label>
            <div className="flex items-center gap-2">
              <div className="flex-1">
                <Input
                  id="profile-height"
                  type="number"
                  inputMode="decimal"
                  min={0}
                  value={height}
                  onChange={(e) => {
                    setHeight(e.target.value);
                    setSaved(false);
                  }}
                  placeholder={heightUnit === "cm" ? "165" : "1.65"}
                />
              </div>
              <UnitToggle
                value={heightUnit}
                options={["cm", "m"]}
                onChange={setHeightUnit}
                label="Unidad de altura"
              />
            </div>
          </div>

          <fieldset className="m-0 flex flex-col gap-2 border-none p-0">
            <legend className="mb-2 font-sans text-label font-semibold text-ink-2">
              Nivel de actividad
            </legend>
            <div
              role="radiogroup"
              aria-label="Nivel de actividad física"
              className="flex flex-wrap gap-2"
            >
              {ACTIVITY_OPTIONS.map((code) => {
                const active = activity === code;
                return (
                  <button
                    key={code}
                    type="button"
                    role="radio"
                    aria-checked={active}
                    onClick={() => {
                      setActivity(code);
                      setSaved(false);
                    }}
                    className={`rounded-input border-2 px-4 py-2.5 text-left font-sans text-[14.5px] font-medium transition-colors duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary ${
                      active ? CHIP_ON : CHIP_OFF
                    }`}
                  >
                    {ACTIVITY_LEVEL_MAP[code] ?? code}
                  </button>
                );
              })}
            </div>
          </fieldset>
        </section>

        <div className="flex flex-col gap-2.5">
          {saved && <Alert variant="success">Cambios guardados</Alert>}
          {saveError && <Alert variant="destructive">{saveError}</Alert>}
          <Button
            onClick={handleSave}
            disabled={saving || !isDirty}
            aria-busy={saving}
            aria-label="Guardar cambios del perfil"
          >
            {saving ? "Guardando…" : "Guardar cambios"}
          </Button>
          <Button
            variant="danger-outline"
            onClick={handleSignOut}
            aria-label="Cerrar sesión"
          >
            Cerrar sesión
          </Button>
          <DeleteAccountSection />
        </div>
      </div>
    </div>
  );
}
