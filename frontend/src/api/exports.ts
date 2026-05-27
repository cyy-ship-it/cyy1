import apiClient from './client';

export const exportsApi = {
  /** Download submissions CSV */
  downloadSubmissions(params?: Record<string, unknown>): Promise<Blob> {
    return apiClient.get('/exports/submissions', { params, responseType: 'blob' });
  },

  /** Download exam results CSV */
  downloadExamResults(examId: string): Promise<Blob> {
    return apiClient.get(`/exports/exam/${examId}/results`, { responseType: 'blob' });
  },

  /** Download knowledge mastery CSV */
  downloadKnowledgeMastery(studentId: string): Promise<Blob> {
    return apiClient.get(`/exports/knowledge-mastery/${studentId}`, { responseType: 'blob' });
  },
};
