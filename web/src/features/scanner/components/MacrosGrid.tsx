import type { Macros } from "@/shared/types";

const MACRO_FIELDS: { key: keyof Macros; label: string; unit: string }[] = [
  { key: "kcal", label: "Kcal", unit: "" },
  { key: "protein", label: "Prot", unit: " g" },
  { key: "carbs", label: "Carbs", unit: " g" },
  { key: "fat", label: "Grasa", unit: " g" },
];

interface MacrosGridProps {
  macros: Macros | undefined;
  /** Tile surface: cream inside a card, white on the page background. */
  tone?: "cream" | "white";
}

/** Renders nothing when there are no macros to show. */
export function MacrosGrid({ macros, tone = "cream" }: MacrosGridProps) {
  if (!macros || !MACRO_FIELDS.some(({ key }) => macros[key] != null)) {
    return null;
  }

  return (
    <div className="grid grid-cols-4 gap-1.5" aria-label="Macros estimados">
      {MACRO_FIELDS.map(({ key, label, unit }) => {
        const v = macros[key];
        if (v == null) return null;
        return (
          <div
            key={key}
            className={`flex flex-col items-center gap-0.5 rounded-input px-1 ${
              tone === "white"
                ? "border border-line bg-white py-3"
                : "bg-cream py-2.5"
            }`}
          >
            <p className="m-0 font-display text-card font-bold text-ink">
              {v}
              {unit}
            </p>
            <p className="m-0 font-sans text-nav font-semibold uppercase tracking-[0.06em] text-muted">
              {label}
            </p>
          </div>
        );
      })}
    </div>
  );
}
