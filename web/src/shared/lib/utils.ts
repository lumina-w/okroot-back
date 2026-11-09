import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

import type { User } from "@/shared/types";

export function cn(...inputs: ClassValue[]): string {
  return twMerge(clsx(inputs));
}

export function getConditionsFromUser(user: User | null | undefined): string[] {
  if (!user) return [];
  const conditions: string[] = [];
  if (user.isCeliaca) conditions.push("Sin TACC");
  if (user.isDiabetica) conditions.push("Diabético");
  if (user.isLactosa) conditions.push("Sin Lactosa");
  return conditions;
}
