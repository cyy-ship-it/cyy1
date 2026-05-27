import apiClient from './client';
import type { Submission, PaginatedResponse } from '@/types';

export const submissionsApi = {
  /** List submissions for current user */
  list(params?: Record<string, unknown>): Promise<{ data: PaginatedResponse<Submission> }> {
    return apiClient.get('/submissions', { params });
  },

  /** Get submission detail */
  getById(id: string): Promise<{ data: Submission }> {
    return apiClient.get(`/submissions/${id}`);
  },

  /** Submit an answer */
  create(data: { question_id: string; student_answer: string; exam_id?: string; time_spent_seconds?: number }): Promise<{ data: Submission }> {
    return apiClient.post('/submissions', data);
  },
};
