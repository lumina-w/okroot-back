import { lazy } from "react";
import type { RouteObject } from "react-router-dom";

import { ProtectedRoute } from "@/shared/components/ProtectedRoute";

const ScannerPage = lazy(() => import("./pages/ScannerPage"));
const ScanHistoryPage = lazy(() => import("./pages/ScanHistoryPage"));
const ScanDetailPage = lazy(() => import("./pages/ScanDetailPage"));
const AvoidFoodsPage = lazy(() => import("./pages/AvoidFoodsPage"));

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
    path: "/scanner/avoid",
    element: (
      <ProtectedRoute>
        <AvoidFoodsPage />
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
