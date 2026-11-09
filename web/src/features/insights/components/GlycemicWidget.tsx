import {
  getClassificationColor,
  type GlycemicSummary,
} from "@/features/insights/types/insights";

interface GlycemicWidgetProps {
  glycemic: GlycemicSummary;
}

const COLOR: Record<
  ReturnType<typeof getClassificationColor>,
  { solid: string; bg: string; label: string }
> = {
  green: {
    solid: "var(--color-ok)",
    bg: "var(--color-ok-bg)",
    label: "var(--color-ok)",
  },
  yellow: {
    solid: "var(--color-caution-bar)",
    bg: "var(--color-caution-bg)",
    label: "var(--color-caution)",
  },
  red: {
    solid: "var(--color-no)",
    bg: "var(--color-no-bg)",
    label: "var(--color-no)",
  },
};

const LABEL_ES: Record<"low" | "medium" | "high", string> = {
  low: "Baja",
  medium: "Media",
  high: "Alta",
};

function dayLabel(date: string): string {
  const d = new Date(`${date}T00:00:00`);
  return ["D", "L", "M", "M", "J", "V", "S"][d.getDay()];
}

const TITLE = "m-0 font-display text-card font-bold text-ink";
const SHELL =
  "flex flex-col gap-3.5 rounded-card border border-line bg-white p-5";

export function GlycemicWidget({ glycemic }: GlycemicWidgetProps) {
  const overall = COLOR[getClassificationColor(glycemic.weeklyClassification)];

  if (glycemic.days.length === 0) {
    return (
      <div className={SHELL}>
        <h3 className={TITLE}>Carga glucémica</h3>
        <p className="m-0 py-4 text-center font-sans text-body-sm text-muted">
          Sin datos de carga glucémica esta semana.
        </p>
      </div>
    );
  }

  const maxGl = Math.max(...glycemic.days.map((d) => d.estimatedGl), 1);

  return (
    <div className={SHELL}>
      <h3 className={TITLE}>Carga glucémica</h3>

      <div className="flex items-baseline gap-2.5">
        <p className="m-0 font-display text-[32px] font-extrabold tracking-[-0.04em] text-ink">
          {glycemic.weeklyAvgGl.toFixed(1).replace(".", ",")}
        </p>
        <span
          className="rounded-full px-2.5 py-1 font-sans text-label font-semibold"
          style={{ background: overall.bg, color: overall.label }}
        >
          {LABEL_ES[glycemic.weeklyClassification]}
        </span>
        <span className="font-sans text-[12.5px] text-muted">
          promedio diario
        </span>
      </div>

      {glycemic.alert && (
        <p className="m-0 rounded-input bg-caution-bg px-4 py-3 font-sans text-label text-caution">
          {glycemic.alert}
        </p>
      )}

      <div
        role="list"
        aria-label="Carga glucémica por día"
        className="grid h-[90px] items-end gap-2"
        style={{
          gridTemplateColumns: `repeat(${glycemic.days.length}, minmax(0, 1fr))`,
        }}
      >
        {glycemic.days.map((d) => {
          const color = COLOR[getClassificationColor(d.classification)].solid;
          const h = Math.max(6, Math.round((d.estimatedGl / maxGl) * 100));
          return (
            <div
              key={d.date}
              role="listitem"
              className="flex h-full flex-col items-center justify-end gap-1.5"
            >
              <div
                style={{ height: `${h}%`, background: color }}
                className="w-full rounded-lg"
                aria-label={`${d.date}: GL ${d.estimatedGl.toFixed(0)}, clasificación ${d.classification}`}
              />
              <span className="font-sans text-nav font-semibold text-muted">
                {dayLabel(d.date)}
              </span>
            </div>
          );
        })}
      </div>

      <div className="flex gap-3.5 font-sans text-micro font-normal normal-case tracking-normal text-muted">
        {(["green", "yellow", "red"] as const).map((k, i) => (
          <span key={k} className="flex items-center gap-[5px]">
            <span
              className="h-2 w-2 rounded-full"
              style={{ background: COLOR[k].solid }}
              aria-hidden="true"
            />
            {["Baja", "Media", "Alta"][i]}
          </span>
        ))}
      </div>
    </div>
  );
}
