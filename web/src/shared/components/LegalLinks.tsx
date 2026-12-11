import { cn } from "@/shared/lib/utils";

const LEGAL_LINKS = [
  { label: "Privacidad", href: "https://okroot.co/privacidad/" },
  { label: "Términos", href: "https://okroot.co/terminos/" },
  { label: "Habeas Data", href: "https://okroot.co/habeas-data/" },
] as const;

interface LegalLinksProps {
  className?: string;
}

/**
 * Reusable row of legal links (`Privacidad · Términos · Habeas Data`)
 * pointing to `https://okroot.co/<legal>/`, used in Login, Register, and Profile (App y cuenta).
 */
export function LegalLinks({ className }: LegalLinksProps) {
  return (
    <nav
      aria-label="Enlaces legales"
      className={cn(
        "flex flex-wrap items-center justify-center gap-x-2 gap-y-1 font-sans text-label text-faint",
        className,
      )}
    >
      {LEGAL_LINKS.map((item, idx) => (
        <span key={item.href} className="inline-flex items-center gap-2">
          {idx > 0 && (
            <span aria-hidden="true" className="text-line-strong">
              ·
            </span>
          )}
          <a
            href={item.href}
            target="_blank"
            rel="noopener noreferrer"
            className="rounded font-medium text-muted transition-colors duration-150 hover:text-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
          >
            {item.label}
          </a>
        </span>
      ))}
    </nav>
  );
}
