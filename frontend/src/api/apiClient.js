// Backend base URL
export const BASE_URL = import.meta.env.VITE_BACKEND_URL;

function formatErrorDetail(detail, fallback) {
  if (!detail) return fallback;

  // FastAPI validation errors: array of { loc, msg, type }
  if (Array.isArray(detail)) {
    return detail
      .map((err) => {
        const field = Array.isArray(err.loc) ? err.loc.join(".") : err.loc;
        return `${field}: ${err.msg}`;
      })
      .join(" | ");
  }

  // Plain string detail
  if (typeof detail === "string") return detail;

  // Fallback: stringify whatever shape it is
  try {
    return JSON.stringify(detail);
  } catch {
    return fallback;
  }
}

// iOS (Safari and every iOS browser) blocks cross-site cookies, so the login
// token is also kept here and sent as a Bearer header. Desktop still uses the cookie.
const TOKEN_KEY = "ps_access_token";
let memoryToken = null;

export function getAuthToken() {
  try {
    return localStorage.getItem(TOKEN_KEY) || memoryToken;
  } catch {
    return memoryToken;
  }
}

export function setAuthToken(token) {
  memoryToken = token || null;
  try {
    if (token) localStorage.setItem(TOKEN_KEY, token);
    else localStorage.removeItem(TOKEN_KEY);
  } catch {
    // storage unavailable (private mode) — token stays in memory for this session
  }
}

export async function apiRequest(path, options = {}) {
  const isFormData = options.body instanceof FormData;

  const token = getAuthToken();
  const res = await fetch(`${BASE_URL}${path}`, {
    credentials: "include", // Send httpOnly cookies
    headers: {
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      // Only force JSON content-type when the body isn't FormData.
      // For FormData, the browser must set its own Content-Type
      // (including the multipart boundary) or the server can't parse it.
      ...(isFormData ? {} : { "Content-Type": "application/json" }),
      ...(options.headers || {}),
    },
    ...options,
  });

  let data = null;
  try {
    data = await res.json();
  } catch (err) {
    // Response has no JSON body
  }

  if (!res.ok) {
    const message = formatErrorDetail(data?.detail, data?.message || res.statusText);
    console.error(`API Error [${res.status}] ${path}:`, data);
    const error = new Error(message);
    error.status = res.status;
    error.detail = data?.detail;
    throw error;
  }

  return data;
}