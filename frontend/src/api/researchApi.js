import { apiRequest } from './apiClient';

/** Research dataset review. The server decides eligibility and the label; the client only sends Accept / Reject. */
export const ResearchAPI = {
  byChickens: (ids) => apiRequest(`/api/research/samples/by-chickens?ids=${ids.join(',')}`),

  review: (sampleId, decision) =>
    apiRequest(`/api/research/samples/${sampleId}/review`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ decision }),
    }),
};
