import { apiRequest } from '../../../api/apiClient';

export function countChickens({ scanSessionId, imageFile, angle = 'FRONT', mode = 'multiple', sameChicken = null }) {
  const formData = new FormData();
  formData.append('scan_session_id', scanSessionId);
  formData.append('image', imageFile);
  formData.append('angle', angle);
  formData.append('mode', mode);
  if (sameChicken != null) formData.append('same_chicken', String(sameChicken)); // Enhanced Scan top photo

  return apiRequest('/api/detection/count', {
    method: 'POST',
    body: formData,
  });
}
