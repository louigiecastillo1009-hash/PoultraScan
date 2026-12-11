import { apiRequest } from '../../../api/apiClient';

export function countChickens({ scanSessionId, imageFile, angle = 'FRONT', mode = 'multiple' }) {
  const formData = new FormData();
  formData.append('scan_session_id', scanSessionId);
  formData.append('image', imageFile);
  formData.append('angle', angle);
  formData.append('mode', mode);

  return apiRequest('/api/detection/count', {
    method: 'POST',
    body: formData,
  });
}
