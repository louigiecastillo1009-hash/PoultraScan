import { apiRequest } from '../../../api/apiClient';

// Photographs of one scan with their pixel size and the detections stored when the scan was made.
export function getScanPhotos(scanSessionId) {
  return apiRequest(`/api/scan-sessions/${scanSessionId}/photos`, { method: 'GET' });
}
