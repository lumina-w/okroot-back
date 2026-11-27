interface HeaderProps {
  eyebrow?: string;
  /** "primary" renders the eyebrow as a solid violet pill (Pro surfaces). */
  eyebrowTone?: "default" | "primary";
  title: React.ReactNode;
}

/** Screen title block: eyebrow pill + 40/800 title (DESIGN-SYSTEM §9). */
export function Header({
  eyebrow,
  eyebrowTone = "default",
  title,
}: HeaderProps) {
  return (
    <header className="flex flex-col items-start gap-3 px-5 pt-7">
      {eyebrow && (
        <p
          className={`m-0 rounded-full border px-3 py-1.5 font-sans text-micro font-semibold leading-none tracking-normal ${
            eyebrowTone === "primary"
              ? "border-primary bg-primary text-white"
              : "border-line bg-white text-violet-deep"
          }`}
        >
          {eyebrow}
        </p>
      )}
      <h1 className="m-0 font-display text-title font-extrabold text-ink">
        {title}
      </h1>
    </header>
  );
}
