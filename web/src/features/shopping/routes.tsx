import { lazy } from "react";
import type { RouteObject } from "react-router-dom";

import { ProtectedRoute } from "@/shared/components/ProtectedRoute";

const ShoppingListPage = lazy(() => import("./pages/ShoppingListPage"));
const ShoppingList = lazy(() => import("./pages/ShoppingList"));
const ShoppingListUpload = lazy(() => import("./pages/ShoppingListUpload"));

export const shoppingRoutes: RouteObject[] = [
  {
    path: "/recipes/shopping-list",
    element: (
      <ProtectedRoute>
        <ShoppingListPage />
      </ProtectedRoute>
    ),
  },
  {
    path: "/shopping-list",
    element: (
      <ProtectedRoute>
        <ShoppingList />
      </ProtectedRoute>
    ),
  },
  {
    path: "/shopping-list/upload",
    element: (
      <ProtectedRoute>
        <ShoppingListUpload />
      </ProtectedRoute>
    ),
  },
];
