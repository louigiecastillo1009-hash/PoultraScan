import { apiRequest } from '../../../api/apiClient';

/** Deterministic CV validation (no AI provider, no database writes). */
export function validateScanImage({ image, mode, signal, timeoutMs = 45000 }) {
  const formData = new FormData();
  formData.append('image', image, image.name || 'frame.jpg');
  formData.append('mode', mode);
  return apiRequest('/api/scan/validate', { method: 'POST', body: formData, signal, timeoutMs });
}
