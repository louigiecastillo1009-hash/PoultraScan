import { apiRequest } from '../../../api/apiClient';
import { prepareUpload } from '../../../utils/imagePrep';

export async function predictDisease({ scanSessionId, imageType, file, reportedSymptoms = [] }) {
  const formData = new FormData();
  formData.append('scan_session_id', scanSessionId);
  formData.append('image_type', imageType);
  // Detection already persisted the source; do not upload the image twice.
  if (file) formData.append('file', await prepareUpload(file)); // no current caller sends one; if it ever does, it is bounded too
  if (reportedSymptoms.length) formData.append('reported_symptoms', JSON.stringify(reportedSymptoms));

  return apiRequest('/api/ai/predict', {
    method: 'POST',
    body: formData,
  });
}
