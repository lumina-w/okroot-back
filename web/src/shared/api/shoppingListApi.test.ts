import { describe, expect, it, beforeEach } from "vitest";

import { configureApiAuth } from "@/shared/api";
import { shoppingListApi } from "./shoppingListApi";

describe("shoppingListApi", () => {
  beforeEach(() => {
    configureApiAuth({
      getAccessToken: () => "access.tok",
      refreshAccessToken: async () => null,
      onUnauthorized: () => {},
    });
  });

  it("getShoppingList returns mapped ingredients + recipes", async () => {
    const list = await shoppingListApi.getShoppingList();
    expect(list.ingredients).toContain("80g avena");
    expect(list.recipesIncluded).toHaveLength(2);
    expect(list.recipesIncluded[0].recipeId).toBe(1);
    expect(list.recipesIncluded[0].recipeName).toBe("Avena nocturna");
  });
});
