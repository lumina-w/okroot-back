import { lazy } from "react";
import type { RouteObject } from "react-router-dom";

import { ProtectedRoute } from "@/shared/components/ProtectedRoute";

const ScannerPage = lazy(() => import("./pages/ScannerPage"));
const ScanHistoryPage = lazy(() => import("./pages/ScanHistoryPage"));
const ScanDetailPage = lazy(() => import("./pages/ScanDetailPage"));

export const scannerRoutes: RouteObject[] = [
  {
    path: "/scanner",
    element: (
      <ProtectedRoute>
        <ScannerPage />
      </ProtectedRoute>
    ),
  },
  {
    path: "/scanner/history",
    element: (
      <ProtectedRoute>
        <ScanHistoryPage />
      </ProtectedRoute>
    ),
  },
  {
    path: "/scanner/history/:id",
    element: (
      <ProtectedRoute>
        <ScanDetailPage />
      </ProtectedRoute>
    ),
  },
];
