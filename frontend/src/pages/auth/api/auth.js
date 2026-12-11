import { apiRequest, setAuthToken } from '../../../api/apiClient';

export function registerUser({ fullname, username, email, password }) {
  return apiRequest('/api/auth/register', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ fullname, username, email, password }),
  });
}

export async function loginUser({ email, password, rememberMe }) {
  const data = await apiRequest('/api/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password, remember_me: !!rememberMe }),
  });
  setAuthToken(data?.access_token);
  return data;
}

export async function logoutUser() {
  try {
    return await apiRequest('/api/auth/logout', {
      method: 'POST',
    });
  } finally {
    setAuthToken(null);
  }
}

export function getCurrentUser() {
  return apiRequest('/api/auth/me', {
    method: 'GET',
  });
}

export async function googleLogin(credential) {
  const data = await apiRequest('/api/auth/google', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ credential }),
  });
  setAuthToken(data?.access_token);
  return data;
}

export function forgotPassword(email) {
  return apiRequest('/api/auth/forgot-password', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email }),
  });
}

export function verifyResetCode(token) {
  return apiRequest('/api/auth/verify-reset-code', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ token }),
  });
}

export function resetPassword({ token, newPassword }) {
  return apiRequest('/api/auth/reset-password', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ token, new_password: newPassword }),
  });
}

export function checkServerHealth() {
  return apiRequest('/api/health', {
    method: 'GET',
  });
}

export async function verifyEmail(token) {
  const data = await apiRequest('/api/auth/verify-email', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ token }),
  });
  // Verifying also signs the person in; keep the fresh session token like a normal login does.
  if (data?.session && data?.access_token) setAuthToken(data.access_token);
  return data;
}

export function resendVerification(email) {
  return apiRequest('/api/auth/resend-verification', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email }),
  });
}
