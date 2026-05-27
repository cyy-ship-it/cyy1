import apiClient from './client';
import type { Exam, ExamDetail, ExamCreateRequest, PaginatedResponse } from '@/types';

export const examsApi = {
  /** List exams with filters */
  list(params?: Record<string, unknown>): Promise<{ data: PaginatedResponse<Exam> }> {
    return apiClient.get('/exams', { params });
  },

  /** Get exam detail with questions */
  getById(id: string): Promise<{ data: ExamDetail }> {
    return apiClient.get(`/exams/${id}`);
  },

  /** Create a new exam */
  create(data: ExamCreateRequest): Promise<{ data: Exam }> {
    return apiClient.post('/exams', data);
  },

  /** Update an exam */
  update(id: string, data: Partial<ExamCreateRequest>): Promise<{ data: Exam }> {
    return apiClient.put(`/exams/${id}`, data);
  },

  /** Delete an exam */
  delete(id: string): Promise<void> {
    return apiClient.delete(`/exams/${id}`);
  },

  /** Publish an exam */
  publish(id: string): Promise<{ data: Exam }> {
    return apiClient.put(`/exams/${id}/publish`);
  },

  /** Close an exam */
  close(id: string): Promise<{ data: Exam }> {
    return apiClient.put(`/exams/${id}/close`);
  },

  /** Get exam results */
  getResults(id: string): Promise<{ data: unknown }> {
    return apiClient.get(`/exams/${id}/results`);
  },

  /** Generate exam using AI */
  generate(data: Record<string, unknown>): Promise<{ data: Exam }> {
    return apiClient.post('/exams/generate', data);
  },

  /** Submit exam answers */
  submit(data: { exam_id: string; answers: { question_id: string; answer: string }[]; time_spent_seconds?: number }): Promise<{ data: unknown }> {
    return apiClient.post('/exams/submit', data);
  },
};
