import { apiRequest } from '../../../api/apiClient';
import { prepareUpload } from '../../../utils/imagePrep';

export async function countChickens({ scanSessionId, imageFile, angle = 'FRONT', mode = 'multiple', sameChicken = null }) {
  const photo = await prepareUpload(imageFile); // already prepared by the earlier check in most flows: returns the same result
  const formData = new FormData();
  formData.append('scan_session_id', scanSessionId);
  formData.append('image', photo);
  formData.append('angle', angle);
  formData.append('mode', mode);
  if (sameChicken != null) formData.append('same_chicken', String(sameChicken)); // Enhanced Scan top photo

  return apiRequest('/api/detection/count', {
    method: 'POST',
    body: formData,
  });
}
