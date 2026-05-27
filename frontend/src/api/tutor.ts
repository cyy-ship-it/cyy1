import apiClient from './client';

export const tutorApi = {
  /** Send a message to AI tutor */
  chat(data: { message: string; subject?: string; grade?: string; conversation_id?: string }): Promise<{ data: { reply: string; conversation_id: string } }> {
    return apiClient.post('/tutor/chat', data);
  },

  /** Stream chat with AI tutor */
  streamChat(data: { message: string; subject?: string; grade?: string; conversation_id?: string }): Promise<Response> {
    const token = localStorage.getItem('access_token');
    return fetch('/api/tutor/chat/stream', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: token ? `Bearer ${token}` : '',
      },
      body: JSON.stringify(data),
    });
  },
};
