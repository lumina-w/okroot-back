import { Suspense, useEffect } from "react";
import { Navigate, useRoutes, type RouteObject } from "react-router-dom";

import { Spinner } from "@/shared/ui";
import { PhoneFrame } from "@/shared/layout/PhoneFrame";
import { syncService } from "@/shared/sync/syncService";
import { useSyncReconciliation } from "@/shared/sync/useSyncReconciliation";
import { useSubscription } from "@/features/payments/hooks/useSubscription";

import { authRoutes } from "@/features/auth/routes";
import { scannerRoutes } from "@/features/scanner/routes";
import { diaryRoutes } from "@/features/diary/routes";
import { recipesRoutes } from "@/features/recipes/routes";
import { shoppingRoutes } from "@/features/shopping/routes";
import { insightsRoutes } from "@/features/insights/routes";
import { paymentsRoutes } from "@/features/payments/routes";
import { marketRoutes } from "@/features/market/routes";
import { sharedRoutes } from "@/shared/routes";

function FullPageSpinner() {
  return (
    <div
      className="min-h-dvh bg-cream flex items-center justify-center"
      aria-label="Cargando…"
      role="status"
    >
      <Spinner size={40} />
    </div>
  );
}

/**
 * Every screen lives inside the 448px device frame (PhoneFrame layout route).
 * Routes are composed from per-feature route arrays; redirects and the
 * fallback are kept exactly as the previous <Routes> tree.
 */
const routes: RouteObject[] = [
  {
    element: <PhoneFrame />,
    children: [
      // OKroot → login (auth flow redirects to /scanner when authed)
      { path: "/", element: <Navigate to="/login" replace /> },

      // Feature + shared routes
      ...authRoutes,
      ...scannerRoutes,
      ...diaryRoutes,
      ...recipesRoutes,
      ...shoppingRoutes,
      ...insightsRoutes,
      ...paymentsRoutes,
      ...marketRoutes,
      ...sharedRoutes,

      // Back-compat: old /pro route now points at the upgrade flow
      { path: "/pro", element: <Navigate to="/upgrade" replace /> },

    ],
  },
];

export default function App() {
  useSyncReconciliation();
  useSubscription(); // initial GET /payments/subscription/ on app mount

  useEffect(() => {
    syncService.start();
    return () => {
      syncService.stop();
    };
  }, []);

  const element = useRoutes(routes);

  return <Suspense fallback={<FullPageSpinner />}>{element}</Suspense>;
}
