import { apiRequest } from '../../../api/apiClient';

/** Deterministic CV validation (no AI provider, no database writes). */
export function validateScanImage({ image, mode, signal, timeoutMs = 45000, final = false }) {
  const formData = new FormData();
  formData.append('image', image, image.name || 'frame.jpg');
  formData.append('mode', mode);
  // final = a photo being submitted (upload or captured frame): also gets the 'is it a chicken?' check.
  if (final) formData.append('final', 'true');
  return apiRequest('/api/scan/validate', { method: 'POST', body: formData, signal, timeoutMs });
}
