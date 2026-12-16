import { plainError } from "../utils/plainLanguage.js";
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

// Every request ends: no call can leave a screen loading forever, whatever the network or proxy does.
const DEFAULT_TIMEOUT_MS = 120000;

const FRIENDLY = {
  timeout: "The scan is taking too long. Please try again.",
  network: "We couldn't connect. Check your internet connection and try again.",
  unavailable: "The scanning service is temporarily unavailable. Please try again.",
  server: "We couldn't complete that. Please try again.",
};

function failure(kind, status, detail) {
  const error = new Error(FRIENDLY[kind]);
  error.kind = kind;
  error.status = status;
  error.detail = detail;
  error.retryable = true;
  return error;
}

export async function apiRequest(path, options = {}) {
  const { timeoutMs = DEFAULT_TIMEOUT_MS, signal: callerSignal, ...fetchOptions } = options;
  options = fetchOptions;
  const isFormData = options.body instanceof FormData;

  const controller = new AbortController();
  let timedOut = false;
  const timer = setTimeout(() => {
    timedOut = true;
    controller.abort();
  }, timeoutMs);
  const forwardAbort = () => controller.abort();
  if (callerSignal) {
    if (callerSignal.aborted) controller.abort();
    else callerSignal.addEventListener("abort", forwardAbort, { once: true });
  }

  try {
    return await send(path, options, isFormData, controller.signal, () => timedOut, callerSignal);
  } finally {
    clearTimeout(timer);
    callerSignal?.removeEventListener("abort", forwardAbort);
  }
}

async function send(path, options, isFormData, signal, wasTimeout, callerSignal) {
  const token = getAuthToken();
  let res;
  try {
    res = await fetch(`${BASE_URL}${path}`, {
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
    signal,
  });
  } catch (err) {
    if (callerSignal?.aborted) throw err; // the caller cancelled on purpose (AbortError)
    throw failure(wasTimeout() ? "timeout" : "network", 0);
  }

  let data = null;
  try {
    data = await res.json();
  } catch (err) {
    if (wasTimeout() || callerSignal?.aborted) {
      if (callerSignal?.aborted) throw err;
      throw failure("timeout", res.status);
    }
    // Response has no JSON body (a proxy error page, for example)
  }

  if (!res.ok) {
    console.error(`API Error [${res.status}] ${path}:`, data);
    // A scan the final completeness gate rejected: the server already wrote the farmer-facing title and message.
    if (data?.code && Array.isArray(data.actions) && data.title) {
      const rejection = new Error(`${data.title}. ${data.detail}`);
      rejection.status = res.status;
      rejection.code = data.code;
      rejection.actions = data.actions;
      rejection.retryable = Boolean(data.retryable);
      rejection.rejection = true;
      throw rejection;
    }
    // Proxy errors and unexpected crashes never show raw server text to a farmer.
    if (res.status === 502 || res.status === 504) throw failure("unavailable", res.status, data?.detail);
    if (res.status === 500) throw failure("server", res.status, data?.detail);
    const message = plainError(
      Object.assign(new Error(formatErrorDetail(data?.detail, data?.message || res.statusText)), { status: res.status }),
    );
    const error = new Error(message);
    error.status = res.status;
    error.detail = data?.detail;
    error.code = data?.code;
    throw error;
  }

  return data;
}

// Fetches a protected file (a scan photograph) as a Blob. Same credentials as every other call, so the photo is
// only ever delivered to the signed-in owner, on iOS (Bearer header) as well as on desktop (cookie).
export async function apiBlob(path, { signal } = {}) {
  const token = getAuthToken();
  const res = await fetch(`${BASE_URL}${path}`, {
    credentials: "include",
    headers: token ? { Authorization: `Bearer ${token}` } : {},
    signal,
  });
  if (!res.ok) {
    const error = new Error("Image unavailable");
    error.status = res.status;
    throw error;
  }
  return res.blob();
}
