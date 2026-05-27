import apiClient from './client';
import type { Notification } from '@/types';

export const notificationsApi = {
  /** List notifications */
  list(params?: Record<string, unknown>): Promise<{ data: Notification[] }> {
    return apiClient.get('/notifications', { params });
  },

  /** Mark a single notification as read */
  markRead(id: string): Promise<{ data: Notification }> {
    return apiClient.put(`/notifications/${id}/read`);
  },

  /** Mark all notifications as read */
  markAllRead(): Promise<{ data: { message: string } }> {
    return apiClient.put('/notifications/read-all');
  },
};
