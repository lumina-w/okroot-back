import { Bookmark, RotateCcw } from "lucide-react";
import { Button } from "../atoms/Button";
import { getVerdictTheme } from "@/shared/lib/verdictTheme";
import type { ScanResult } from "@/shared/types";

interface VerdictCardProps {
  data: ScanResult;
  onSave?: () => void;
  onRescan: () => void;
}

function splitAnalysis(text: string): { title: string; body: string } {
  const trimmed = text.trim();
  if (!trimmed) return { title: "Producto escaneado", body: "" };
  const firstBreak = trimmed.indexOf("\n");
  if (firstBreak === -1) return { title: trimmed, body: "" };
  return {
    title: trimmed.slice(0, firstBreak).trim(),
    body: trimmed.slice(firstBreak + 1).trim(),
  };
}

export function VerdictCard({ data, onSave, onRescan }: VerdictCardProps) {
  const cfg = getVerdictTheme(data.verdict);
  const tags = data.triggered_conditions ?? data.tags ?? [];

  const { title, body } = data.name
    ? { title: data.name, body: data.analysis_text ?? data.analysis ?? "" }
    : splitAnalysis(data.analysis_text ?? data.analysis ?? "");

  const macros = data.macros
    ? [
        { value: data.macros.kcal.toString(), label: "Kcal" },
        { value: `${data.macros.protein} g`, label: "Prot" },
        { value: `${data.macros.carbs} g`, label: "Carbs" },
        { value: `${data.macros.fat} g`, label: "Grasa" },
      ]
    : null;

  return (
    <article
      className="bg-white rounded-hero border border-line overflow-hidden shadow-feature animate-verdict-in"
      aria-label={`Resultado del análisis: ${title}`}
    >
      {/* Header, state colored */}
      <div
        className="flex items-end justify-between gap-3 px-[22px] pt-[22px] pb-5"
        style={{ background: cfg.bg }}
        role="status"
        aria-live="assertive"
        aria-atomic="true"
      >
        <div className="flex flex-col gap-1.5 min-w-0">
          <span
            className="font-sans text-micro font-semibold uppercase leading-none tracking-[0.08em]"
            style={{ color: cfg.fg }}
          >
            {cfg.eyebrow}
          </span>
          <h2 className="font-display font-extrabold text-[26px] leading-[1.05] tracking-[-0.035em] text-ink m-0">
            {title}
          </h2>
          {body && (
            <p className="font-sans text-body-sm text-ink-2 m-0 whitespace-pre-wrap">
              {body}
            </p>
          )}
        </div>
        <span
          className="font-display font-extrabold text-verdict"
          style={{ color: cfg.fg }}
          aria-hidden="true"
        >
          {cfg.big}
        </span>
      </div>

      <div className="px-[22px] pt-3.5 pb-[22px] flex flex-col gap-4">
        {tags.length > 0 && (
          <div className="flex flex-col gap-2">
            <span className="font-sans text-micro font-semibold uppercase leading-none tracking-[0.08em] text-muted">
              Lo que encontró la IA
            </span>
            <ul
              className="flex flex-wrap gap-1.5 p-0 m-0 list-none"
              aria-label="Etiquetas"
            >
              {tags.map((tag) => (
                <li
                  key={tag}
                  className="rounded-full px-3 py-[7px] font-sans text-label font-semibold"
                  style={{ background: cfg.bg, color: cfg.fg }}
                >
                  {tag}
                </li>
              ))}
            </ul>
          </div>
        )}

        {data.cross_contamination_warning && (
          <div
            className="rounded-input bg-caution-bg px-4 py-3 font-sans text-label font-medium text-caution"
            role="note"
          >
            Riesgo de contaminación cruzada
          </div>
        )}

        {macros && (
          <dl
            className="grid grid-cols-4 gap-1.5 m-0"
            aria-label="Información nutricional"
          >
            {macros.map(({ value, label }) => (
              <div
                key={label}
                className="bg-cream rounded-input py-2.5 px-1 flex flex-col items-center gap-0.5"
              >
                <dd className="font-display font-bold text-card text-ink m-0 order-1">
                  {value}
                </dd>
                <dt className="order-2 font-sans text-nav font-semibold uppercase tracking-[0.06em] text-muted">
                  {label}
                </dt>
              </div>
            ))}
          </dl>
        )}

        <div className="flex gap-2.5">
          <Button
            variant={onSave ? "secondary" : "primary"}
            onClick={onRescan}
            fullWidth={!onSave}
            className={onSave ? "flex-1" : undefined}
            aria-label="Escanear otro producto"
            icon={<RotateCcw size={18} strokeWidth={1.8} aria-hidden="true" />}
          >
            Nuevo escaneo
          </Button>
          {onSave && (
            <Button
              variant="primary"
              onClick={onSave}
              className="flex-1"
              icon={<Bookmark size={18} strokeWidth={1.8} aria-hidden="true" />}
            >
              Guardar al diario
            </Button>
          )}
        </div>

        <p className="font-sans text-micro leading-normal text-faint m-0 normal-case tracking-normal">
          Es una ayuda para decidir, no reemplaza el criterio de tu médico.
        </p>
      </div>
    </article>
  );
}
