import apiClient from './client';
import type { Submission, PaginatedResponse } from '@/types';

export const gradingApi = {
  /** List submissions pending review */
  getPending(params?: Record<string, unknown>): Promise<{ data: PaginatedResponse<Submission> }> {
    return apiClient.get('/grading/pending', { params });
  },

  /** List all submissions for grading overview */
  getSubmissions(params?: Record<string, unknown>): Promise<{ data: PaginatedResponse<Submission> }> {
    return apiClient.get('/grading/submissions', { params });
  },

  /** Get submission detail for grading */
  getById(id: string): Promise<{ data: Submission }> {
    return apiClient.get(`/grading/${id}`);
  },

  /** Manually grade a submission */
  grade(id: string, data: { score: number; feedback?: string; grading_details?: Record<string, unknown> }): Promise<{ data: Submission }> {
    return apiClient.put(`/grading/${id}/grade`, data);
  },

  /** Student requests manual review */
  requestReview(id: string): Promise<{ data: Submission }> {
    return apiClient.post(`/grading/${id}/request-review`);
  },
};
