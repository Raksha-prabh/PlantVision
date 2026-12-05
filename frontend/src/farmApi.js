export const API_BASE = "http://127.0.0.1:8000";

const FARM_KEY = "jv_farm_id";

export function getSelectedFarmId() {
  const value = localStorage.getItem(FARM_KEY);
  return value ? Number(value) : null;
}

export function selectFarm(farmId) {
  localStorage.setItem(FARM_KEY, String(farmId));
}

export function clearSelectedFarm() {
  localStorage.removeItem(FARM_KEY);
}

export async function apiRequest(path, options = {}) {
  const { token, method = "GET", body } = options;
  const headers = {};
  if (token) headers.Authorization = `Bearer ${token}`;
  if (body !== undefined) headers["Content-Type"] = "application/json";

  const response = await fetch(`${API_BASE}${path}`, {
    method,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body),
  });

  if (!response.ok) {
    const error = new Error(`Request failed (${response.status}).`);
    error.response = response;
    throw error;
  }

  return response.status === 204 ? null : response.json();
}
