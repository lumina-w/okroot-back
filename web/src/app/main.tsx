import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";

import App from "./App";
import { ErrorBoundary } from "@/shared/components/ErrorBoundary";
import { initAuthBridge } from "@/shared/api";
import "@/styles/globals.css";

initAuthBridge();

// After a redeploy, an open tab still references old chunk hashes. A lazy
// import() then 404s — Suspense can't catch it, so without this the screen
// goes blank. Reload once (rate-limited) to fetch the fresh chunk manifest.
window.addEventListener("vite:preloadError", () => {
  const last = Number(sessionStorage.getItem("chunkReloadAt") ?? 0);
  if (Date.now() - last > 10_000) {
    sessionStorage.setItem("chunkReloadAt", String(Date.now()));
    window.location.reload();
  }
});

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 1000 * 60,
      refetchOnWindowFocus: false,
      retry: 1,
    },
  },
});

const rootEl = document.getElementById("root");
if (!rootEl) throw new Error("Missing #root element in index.html");

createRoot(rootEl).render(
  <StrictMode>
    <ErrorBoundary>
      <QueryClientProvider client={queryClient}>
        <BrowserRouter basename={import.meta.env.BASE_URL}>
          <App />
        </BrowserRouter>
      </QueryClientProvider>
    </ErrorBoundary>
  </StrictMode>,
);
