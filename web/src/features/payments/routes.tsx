import { lazy } from "react";
import type { RouteObject } from "react-router-dom";

import { ProtectedRoute } from "@/shared/components/ProtectedRoute";

const Upgrade = lazy(() => import("./pages/Upgrade"));
const PaymentSuccess = lazy(() => import("./pages/PaymentSuccess"));
const PaymentError = lazy(() => import("./pages/PaymentError"));

export const paymentsRoutes: RouteObject[] = [
  {
    path: "/upgrade",
    element: (
      <ProtectedRoute>
        <Upgrade />
      </ProtectedRoute>
    ),
  },
  {
    path: "/payments/success",
    element: (
      <ProtectedRoute>
        <PaymentSuccess />
      </ProtectedRoute>
    ),
  },
  {
    path: "/payments/error",
    element: (
      <ProtectedRoute>
        <PaymentError />
      </ProtectedRoute>
    ),
  },
];
