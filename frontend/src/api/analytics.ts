import apiClient from './client';
import type { StudentAnalytics, LearningTrendPoint } from '@/types';

export const analyticsApi = {
  /** Get student analytics overview */
  getStudentAnalytics(studentId?: string): Promise<{ data: StudentAnalytics }> {
    const params = studentId ? { student_id: studentId } : {};
    return apiClient.get('/analytics/student', { params });
  },

  /** Get learning trend data */
  getLearningTrend(params: { student_id?: string; subject?: string; period?: string }): Promise<{ data: { data: LearningTrendPoint[] } }> {
    return apiClient.get('/analytics/trend', { params });
  },
};
