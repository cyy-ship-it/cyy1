import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { ConfigProvider } from 'antd';
import zhCN from 'antd/locale/zh_CN';
import MainLayout from '@/layouts/MainLayout';
import AuthLayout from '@/layouts/AuthLayout';
import LoginPage from '@/pages/auth/LoginPage';
import RegisterPage from '@/pages/auth/RegisterPage';
import DashboardPage from '@/pages/dashboard/DashboardPage';
import QuestionsPage from '@/pages/questions/QuestionsPage';
import ExamsPage from '@/pages/exams/ExamsPage';
import ExamDetailPage from '@/pages/exams/ExamDetailPage';
import SubmissionsPage from '@/pages/submissions/SubmissionsPage';
import AnalyticsPage from '@/pages/analytics/AnalyticsPage';
import TutorPage from '@/pages/tutor/TutorPage';
import UsersPage from '@/pages/users/UsersPage';
import GradingPage from '@/pages/grading/GradingPage';
import NotificationsPage from '@/pages/notifications/NotificationsPage';
import { useAuthStore } from '@/hooks/useAuthStore';

/** Protected route wrapper */
const ProtectedRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { isAuthenticated } = useAuthStore();
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }
  return <>{children}</>;
};

const App: React.FC = () => {
  return (
    <ConfigProvider
      locale={zhCN}
      theme={{
        token: {
          colorPrimary: '#1677ff',
          borderRadius: 6,
        },
      }}
    >
      <BrowserRouter>
        <Routes>
          {/* Auth routes */}
          <Route element={<AuthLayout />}>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
          </Route>

          {/* Main app routes */}
          <Route
            path="/"
            element={
              <ProtectedRoute>
                <MainLayout />
              </ProtectedRoute>
            }
          >
            <Route index element={<Navigate to="/dashboard" replace />} />
            <Route path="dashboard" element={<DashboardPage />} />
            <Route path="questions" element={<QuestionsPage />} />
            <Route path="exams" element={<ExamsPage />} />
            <Route path="exams/:id" element={<ExamDetailPage />} />
            <Route path="submissions" element={<SubmissionsPage />} />
            <Route path="analytics" element={<AnalyticsPage />} />
            <Route path="tutor" element={<TutorPage />} />
            <Route path="users" element={<UsersPage />} />
            <Route path="grading" element={<GradingPage />} />
            <Route path="notifications" element={<NotificationsPage />} />
          </Route>

          {/* Fallback */}
          <Route path="*" element={<Navigate to="/dashboard" replace />} />
        </Routes>
      </BrowserRouter>
    </ConfigProvider>
  );
};

export default App;
