import apiClient from './client';
import type { LoginRequest, RegisterRequest, TokenResponse, User, UserUpdateRequest, PasswordChangeRequest } from '@/types';

export const authApi = {
  /** Login and get JWT token */
  login(data: LoginRequest): Promise<{ data: TokenResponse }> {
    return apiClient.post('/auth/login', data);
  },

  /** Register a new user */
  register(data: RegisterRequest): Promise<{ data: TokenResponse }> {
    return apiClient.post('/auth/register', data);
  },

  /** Get current user profile */
  getProfile(): Promise<{ data: User }> {
    return apiClient.get('/auth/me');
  },

  /** Update current user profile */
  updateProfile(data: UserUpdateRequest): Promise<{ data: User }> {
    return apiClient.put('/auth/me', data);
  },

  /** Change password */
  changePassword(data: PasswordChangeRequest): Promise<{ data: { message: string } }> {
    return apiClient.put('/auth/me/password', data);
  },
};
