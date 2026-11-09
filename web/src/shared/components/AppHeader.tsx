import { useNavigate } from "react-router-dom";

import { useAuthStore } from "@/features/auth/stores/auth";
import { BrandMark } from "@/shared/ui";

function initialsOf(name: string | undefined): string {
  if (!name) return "?";
  const parts = name.trim().split(/\s+/).slice(0, 2);
  return parts.map((p) => p[0]?.toUpperCase() ?? "").join("") || "?";
}

export function AppHeader() {
  const user = useAuthStore((s) => s.user);
  const navigate = useNavigate();
  const initials = initialsOf(user?.name);

  return (
    <header
      className="flex items-center justify-between px-5 pt-[54px]"
      aria-label="Barra superior"
    >
      <BrandMark size={22} />
      <button
        type="button"
        onClick={() => navigate("/profile")}
        aria-label={`Abrir perfil de ${user?.name ?? "usuario"}`}
        title={user?.name ?? "Perfil"}
        className="w-11 h-11 rounded-full grid place-items-center bg-white border border-line text-accent font-display font-bold text-[15px] transition-colors duration-150 hover:border-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
      >
        {initials}
      </button>
    </header>
  );
}
