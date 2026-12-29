/**
 * The only place that talks to the backend. Components call these
 * functions; they never use fetch directly.
 */
import { ApiPaths } from "../constants";
import type { AssistantAnswer, DashboardSummary } from "./types";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!response.ok) {
    const body = (await response.json().catch(() => null)) as {
      detail?: string;
    } | null;
    throw new Error(body?.detail ?? `Request failed: ${response.status}`);
  }
  return (await response.json()) as T;
}

export function fetchDashboardSummary(): Promise<DashboardSummary> {
  return request<DashboardSummary>(ApiPaths.dashboardSummary);
}

export function askAssistant(question: string): Promise<AssistantAnswer> {
  return request<AssistantAnswer>(ApiPaths.assistantQuery, {
    method: "POST",
    body: JSON.stringify({ question }),
  });
}
