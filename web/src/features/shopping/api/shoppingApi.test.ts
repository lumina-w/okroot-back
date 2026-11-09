import { describe, it, expect, beforeEach } from "vitest";
import { http, HttpResponse } from "msw";

import { configureApiAuth, API_BASE_URL } from "@/shared/api";
import { shoppingApi } from "./shoppingApi";
import { server } from "@/test/mocks/server";

describe("shoppingApi.listItems", () => {
  beforeEach(() => {
    configureApiAuth({
      getAccessToken: () => "access.tok",
      refreshAccessToken: async () => null,
      onUnauthorized: () => {},
    });
  });

  it("returns raw backend items from a { data: { items } } envelope", async () => {
    server.use(
      http.get(`${API_BASE_URL}/recipes/shopping-list/items/`, () =>
        HttpResponse.json({
          data: {
            items: [
              { id: 1, name: "Arroz", quantity: 2, unit: "kg", category: "granos", checked: false },
            ],
          },
        }),
      ),
    );
    const items = await shoppingApi.listItems();
    expect(items).toEqual([
      { id: 1, name: "Arroz", quantity: 2, unit: "kg", category: "granos", checked: false },
    ]);
  });

  it("accepts a raw array response", async () => {
    server.use(
      http.get(`${API_BASE_URL}/recipes/shopping-list/items/`, () =>
        HttpResponse.json([{ id: 2, name: "Huevo", checked: true }]),
      ),
    );
    const items = await shoppingApi.listItems();
    expect(items).toEqual([{ id: 2, name: "Huevo", checked: true }]);
  });

  it("returns an empty array on an unrecognized shape", async () => {
    server.use(
      http.get(`${API_BASE_URL}/recipes/shopping-list/items/`, () =>
        HttpResponse.json({ detail: "unexpected" }),
      ),
    );
    const items = await shoppingApi.listItems();
    expect(items).toEqual([]);
  });
});
