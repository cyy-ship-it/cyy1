import apiClient from './client';
import type { User, PaginatedResponse } from '@/types';

export const usersApi = {
  /** List users (teacher/admin) */
  list(params?: Record<string, unknown>): Promise<{ data: PaginatedResponse<User> }> {
    return apiClient.get('/users', { params });
  },

  /** Get user detail */
  getById(id: string): Promise<{ data: User }> {
    return apiClient.get(`/users/${id}`);
  },

  /** Update user (teacher/admin) */
  update(id: string, data: Partial<User>): Promise<{ data: User }> {
    return apiClient.put(`/users/${id}`, data);
  },

  /** Toggle user active status (admin only) */
  toggleActive(id: string): Promise<{ data: User }> {
    return apiClient.put(`/users/${id}/toggle-active`);
  },

  /** Get student learning stats */
  getStats(id: string): Promise<{ data: Record<string, unknown> }> {
    return apiClient.get(`/users/${id}/stats`);
  },
};
