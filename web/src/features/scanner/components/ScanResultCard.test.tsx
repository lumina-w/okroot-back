import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";

import { ScanResultCard } from "./ScanResultCard";
import type { ScanResultDomain } from "@/features/scanner/types/scanner";

function makeResult(overrides: Partial<ScanResultDomain> = {}): ScanResultDomain {
  return {
    id: 1,
    verdict: "no",
    riskLevel: "contains",
    analysisText: "Contiene gluten.",
    triggeredConditions: ["celiac"],
    productName: "Galletas de arroz",
    brand: "Marca X",
    ...overrides,
  };
}

describe("ScanResultCard", () => {
  it("renders product name, brand and analysis text", () => {
    render(<ScanResultCard result={makeResult()} onRescan={vi.fn()} />);
    expect(screen.getByText("Galletas de arroz")).toBeDefined();
    expect(screen.getByText("Marca X")).toBeDefined();
    expect(screen.getByText("Contiene gluten.")).toBeDefined();
  });

  it("falls back to a placeholder product name", () => {
    render(
      <ScanResultCard
        result={makeResult({ productName: null })}
        onRescan={vi.fn()}
      />,
    );
    expect(screen.getByText("Producto sin nombre")).toBeDefined();
  });

  it("shows the unknown-verdict fallback copy when analysisText is empty", () => {
    render(
      <ScanResultCard
        result={makeResult({ verdict: "unknown", analysisText: "" })}
        onRescan={vi.fn()}
      />,
    );
    expect(screen.getByText(/No pudimos leer la etiqueta/)).toBeDefined();
  });

  it("renders triggered condition pills", () => {
    render(
      <ScanResultCard
        result={makeResult({ triggeredConditions: ["celiac", "lactosa"] })}
        onRescan={vi.fn()}
      />,
    );
    expect(screen.getByText("celiac")).toBeDefined();
    expect(screen.getByText("lactosa")).toBeDefined();
  });

  it("shows the cross-contamination warning when present", () => {
    render(
      <ScanResultCard
        result={makeResult({ crossContaminationWarning: true })}
        onRescan={vi.fn()}
      />,
    );
    expect(
      screen.getByText(/Posible contaminación cruzada/),
    ).toBeDefined();
  });

  it("renders macros via MacrosGrid when present", () => {
    render(
      <ScanResultCard
        result={makeResult({
          macros: { kcal: 120, protein: 3, carbs: 20, fat: 2 },
        })}
        onRescan={vi.fn()}
      />,
    );
    expect(screen.getByLabelText("Macros estimados")).toBeDefined();
  });

  it("renders hidden ingredients and suggested complements", () => {
    render(
      <ScanResultCard
        result={makeResult({
          hiddenIngredients: ["trazas de soja"],
          suggestedComplements: ["arroz integral"],
        })}
        onRescan={vi.fn()}
      />,
    );
    expect(screen.getByText("trazas de soja")).toBeDefined();
    expect(screen.getByText("arroz integral")).toBeDefined();
  });

  it("calls onRescan when 'Nuevo escaneo' is clicked", () => {
    const onRescan = vi.fn();
    render(<ScanResultCard result={makeResult()} onRescan={onRescan} />);
    fireEvent.click(screen.getByText("Nuevo escaneo"));
    expect(onRescan).toHaveBeenCalledOnce();
  });
});
