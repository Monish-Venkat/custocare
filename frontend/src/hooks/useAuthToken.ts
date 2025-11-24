const STORAGE_KEY = "custtcare_auth";

export function getAuthToken() {
  const cached = localStorage.getItem(STORAGE_KEY);
  if (!cached) return null;
  try {
    const parsed = JSON.parse(cached);
    return parsed.token;
  } catch {
    return null;
  }
}

