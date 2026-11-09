import { todayIsoDate } from "@/shared/lib/dateUtils";
import type { WeeklyDay } from "@/features/insights/types/insights";

interface WeeklyChartProps {
  days: WeeklyDay[];
  calorieTarget?: number;
}

function dayLabel(date: string): string {
  const d = new Date(`${date}T00:00:00`);
  return ["D", "L", "M", "M", "J", "V", "S"][d.getDay()];
}

/** Bar chart of calories per day with a dashed goal line. */
export function WeeklyChart({ days, calorieTarget = 2000 }: WeeklyChartProps) {
  if (days.length === 0) {
    return (
      <p className="py-6 text-center font-sans text-body-sm text-muted">
        Sin datos para esta semana.
      </p>
    );
  }

  const today = todayIsoDate();
  // Same proportion as the design: goal at ~82% of the chart height.
  const max = Math.max(
    calorieTarget * (2200 / 1800),
    ...days.map((d) => d.totalCalories),
  );
  const targetPct = (calorieTarget / max) * 100;

  return (
    <div className="flex flex-col gap-3.5 rounded-card border border-line bg-white p-5">
      <div className="flex items-baseline justify-between">
        <h3 className="m-0 font-display text-card font-bold text-ink">
          Calorías por día
        </h3>
        <span className="font-sans text-[12.5px] text-muted">
          Meta {calorieTarget}
        </span>
      </div>

      <div
        role="img"
        aria-label="Gráfico semanal de calorías por día"
        className="relative grid h-[150px] items-end gap-2"
        style={{
          gridTemplateColumns: `repeat(${days.length}, minmax(0, 1fr))`,
        }}
      >
        <div
          aria-hidden="true"
          className="absolute inset-x-0 border-t-[1.5px] border-dashed border-violet-line"
          style={{ bottom: `${targetPct}%` }}
        />
        {days.map((d) => {
          const isToday = d.date === today;
          const over = d.totalCalories > calorieTarget;
          const h = Math.max(6, Math.round((d.totalCalories / max) * 100));
          return (
            <div
              key={d.date}
              className="flex h-full flex-col items-center justify-end"
            >
              <div
                className={`box-border w-full rounded-[10px] border transition-[height] duration-300 ${
                  isToday
                    ? "border-primary bg-violet-mist"
                    : over
                      ? "border-transparent bg-caution-bar"
                      : "border-transparent bg-primary"
                }`}
                style={{ height: `${h}%` }}
                aria-label={`${d.date}: ${Math.round(d.totalCalories)} kcal`}
              />
            </div>
          );
        })}
      </div>

      <div
        className="grid gap-2"
        style={{
          gridTemplateColumns: `repeat(${days.length}, minmax(0, 1fr))`,
        }}
        aria-hidden="true"
      >
        {days.map((d) => (
          <span
            key={d.date}
            className="text-center font-sans text-micro font-semibold leading-none tracking-normal text-muted"
          >
            {dayLabel(d.date)}
          </span>
        ))}
      </div>
    </div>
  );
}
