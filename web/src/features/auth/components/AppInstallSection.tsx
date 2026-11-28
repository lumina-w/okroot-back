import { useState } from "react";
import { Check, Download, Smartphone } from "lucide-react";

import { Alert, Button } from "@/shared/ui";
import { LegalLinks } from "@/shared/components/LegalLinks";
import { isNativeApp } from "@/shared/lib/platform";
import { usePwaInstall } from "@/shared/lib/usePwaInstall";

const APP_VERSION = "0.1.0 · MVP";

/** Profile card for installing the OKroot PWA and displaying the app version. */
export function AppInstallSection() {
  const { canInstall, isInstalled, isIosSafari, promptInstall } = usePwaInstall();
  const [manualHint, setManualHint] = useState<string | null>(null);
  const native = isNativeApp();

  async function handleInstall() {
    if (canInstall) {
      setManualHint(null);
      await promptInstall();
      return;
    }
    setManualHint(
      isIosSafari
        ? "En Safari, toca Compartir y luego «Añadir a pantalla de inicio»."
        : "Abre el menú del navegador y elige «Instalar aplicación» o «Añadir a pantalla de inicio».",
    );
  }

  return (
    <section
      aria-labelledby="profile-app"
      className="flex flex-col gap-3 rounded-card border border-line bg-surface p-5 shadow-card"
    >
      <h2
        id="profile-app"
        className="m-0 font-display text-card font-extrabold text-ink"
      >
        App
      </h2>

      {!native && (
        <div className="flex items-center justify-between gap-3">
          <div className="flex min-w-0 items-center gap-3">
            <span
              className="grid h-10 w-10 shrink-0 place-items-center rounded-input bg-violet-soft text-accent"
              aria-hidden="true"
            >
              <Smartphone size={18} strokeWidth={1.8} />
            </span>
            <div className="min-w-0">
              <p className="m-0 font-sans text-body-sm font-semibold text-ink">
                {isInstalled ? "OKroot instalada" : "Instalar OKroot"}
              </p>
              <p className="m-0 font-sans text-label text-muted">
                {isInstalled
                  ? "Ya estás usando la app en tu dispositivo"
                  : "Acceso desde tu pantalla de inicio y uso sin conexión"}
              </p>
            </div>
          </div>

          {isInstalled ? (
            <span className="inline-flex shrink-0 items-center gap-1 rounded-full bg-violet-soft px-3 py-1.5 font-sans text-label font-semibold text-accent">
              <Check size={14} strokeWidth={2} aria-hidden="true" />
              Instalada
            </span>
          ) : (
            <Button
              variant="primary"
              fullWidth={false}
              onClick={handleInstall}
              className="h-10 shrink-0 px-4 text-sm text-white"
              icon={<Download size={16} strokeWidth={1.8} aria-hidden="true" />}
            >
              Instalar
            </Button>
          )}
        </div>
      )}

      {manualHint && !isInstalled && (
        <Alert variant="info">{manualHint}</Alert>
      )}

      <div
        className={`flex items-center justify-between gap-3 ${
          native ? "" : "border-t border-line pt-3"
        }`}
      >
        <span className="font-sans text-body-sm font-medium text-ink">
          Versión
        </span>
        <span className="font-sans text-body-sm text-muted">
          {APP_VERSION}
        </span>
      </div>

      <div className="border-t border-line pt-3">
        <LegalLinks />
      </div>
    </section>
  );
}
