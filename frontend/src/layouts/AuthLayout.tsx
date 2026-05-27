import React from 'react';
import { Outlet } from 'react-router-dom';
import { Layout, Typography, theme } from 'antd';
import { BookOutlined } from '@ant-design/icons';

const { Content } = Layout;
const { Title, Text } = Typography;

const AuthLayout: React.FC = () => {
  const { token } = theme.useToken();

  return (
    <Layout
      style={{
        minHeight: '100vh',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        background: token.colorBgLayout,
      }}
    >
      <Content
        style={{
          width: 400,
          padding: 40,
          background: token.colorBgContainer,
          borderRadius: token.borderRadiusLG,
          boxShadow: token.boxShadow,
        }}
      >
        <div style={{ textAlign: 'center', marginBottom: 32 }}>
          <BookOutlined style={{ fontSize: 48, color: token.colorPrimary }} />
          <Title level={3} style={{ marginTop: 16, marginBottom: 4 }}>
            Smart Learning System
          </Title>
          <Text type="secondary">智能学习系统</Text>
        </div>
        <Outlet />
      </Content>
    </Layout>
  );
};

export default AuthLayout;
