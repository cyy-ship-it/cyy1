import apiClient from './client';
import type { Question, QuestionSearchParams, QuestionGenerateRequest, PaginatedResponse } from '@/types';

export const questionsApi = {
  /** Search questions with filters */
  search(params: QuestionSearchParams): Promise<{ data: PaginatedResponse<Question> }> {
    return apiClient.get('/questions', { params });
  },

  /** Get question by ID */
  getById(id: string): Promise<{ data: Question }> {
    return apiClient.get(`/questions/${id}`);
  },

  /** Create a new question */
  create(data: Partial<Question>): Promise<{ data: Question }> {
    return apiClient.post('/questions', data);
  },

  /** Update a question */
  update(id: string, data: Partial<Question>): Promise<{ data: Question }> {
    return apiClient.put(`/questions/${id}`, data);
  },

  /** Delete a question */
  delete(id: string): Promise<void> {
    return apiClient.delete(`/questions/${id}`);
  },

  /** Generate questions using AI */
  generate(data: QuestionGenerateRequest): Promise<{ data: Question[] }> {
    return apiClient.post('/questions/generate', data);
  },
};
