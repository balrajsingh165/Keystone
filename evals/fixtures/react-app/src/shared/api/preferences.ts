import { http } from "./client";

/** Server-side user preferences: stored per user, available on every device they sign in from. */
export type PreferenceKey = "lastSelectedAccount" | "language" | "dashboardLayout";

export async function getPreference(key: PreferenceKey): Promise<string | null> {
  const { data } = await http.get<{ key: string; value: string | null }>(`/preferences/${key}`);
  return data.value;
}

export async function savePreference(key: PreferenceKey, value: string): Promise<void> {
  await http.put(`/preferences/${key}`, { value });
}
