interface BrandMarkProps {
  size?: number;
  className?: string;
  inverse?: boolean;
}

export function BrandMark({
  size = 24,
  className,
  inverse = false,
}: BrandMarkProps) {
  return (
    <span
      role="img"
      aria-label="OKroot"
      className={className}
      style={{
        display: "inline-flex",
        alignItems: "baseline",
        fontFamily: "var(--font-display)",
        fontSize: size,
        lineHeight: 1,
        letterSpacing: "-0.04em",
        flexShrink: 0,
      }}
    >
      <span style={{ color: "var(--color-primary)", fontWeight: 800 }}>OK</span>
      <span
        style={{
          color: inverse ? "var(--color-violet-on)" : "var(--color-ink)",
          fontWeight: 500,
        }}
      >
        root
      </span>
    </span>
  );
}
