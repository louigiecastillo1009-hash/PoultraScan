import { apiRequest } from '../../../api/apiClient';
import { prepareUpload } from '../../../utils/imagePrep';

/** Deterministic CV validation (no AI provider, no database writes). */
export async function validateScanImage({ image, mode, signal, timeoutMs = 45000, final = false }) {
  // A submitted photo that is too large (or in a format the server cannot read) is optimized automatically; an acceptable
  // one is sent as it is. Prepared once per file, so the later detection upload reuses the same result. Live frames are tiny.
  const photo = final ? await prepareUpload(image, { signal }) : image;
  const formData = new FormData();
  formData.append('image', photo, photo.name || 'frame.jpg');
  formData.append('mode', mode);
  // final = a photo being submitted (upload or captured frame): also gets the 'is it a chicken?' check.
  if (final) formData.append('final', 'true');
  return apiRequest('/api/scan/validate', { method: 'POST', body: formData, signal, timeoutMs });
}
