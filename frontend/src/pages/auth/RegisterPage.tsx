import React from 'react';
import { Form, Input, Button, Select, message } from 'antd';
import { UserOutlined, LockOutlined, MailOutlined } from '@ant-design/icons';
import { useNavigate, Link } from 'react-router-dom';
import { useAuthStore } from '@/hooks/useAuthStore';
import { GRADE_OPTIONS } from '@/utils/constants';

const RegisterPage: React.FC = () => {
  const [form] = Form.useForm();
  const navigate = useNavigate();
  const { register, isLoading } = useAuthStore();

  const handleSubmit = async (values: {
    username: string;
    email: string;
    password: string;
    confirmPassword: string;
    nickname?: string;
    grade?: string;
  }) => {
    try {
      await register({
        username: values.username,
        email: values.email,
        password: values.password,
        nickname: values.nickname,
        grade: values.grade,
      });
      message.success('注册成功');
      navigate('/dashboard');
    } catch {
      message.error('注册失败，请重试');
    }
  };

  return (
    <Form form={form} onFinish={handleSubmit} layout="vertical" size="large">
      <Form.Item
        name="username"
        rules={[
          { required: true, message: '请输入用户名' },
          { min: 3, message: '用户名至少3个字符' },
        ]}
      >
        <Input prefix={<UserOutlined />} placeholder="用户名" />
      </Form.Item>
      <Form.Item
        name="email"
        rules={[
          { required: true, message: '请输入邮箱' },
          { type: 'email', message: '请输入有效的邮箱地址' },
        ]}
      >
        <Input prefix={<MailOutlined />} placeholder="邮箱" />
      </Form.Item>
      <Form.Item
        name="nickname"
      >
        <Input placeholder="昵称（选填）" />
      </Form.Item>
      <Form.Item
        name="grade"
      >
        <Select placeholder="年级（选填）" allowClear>
          {GRADE_OPTIONS.map((g) => (
            <Select.Option key={g} value={g}>{g}</Select.Option>
          ))}
        </Select>
      </Form.Item>
      <Form.Item
        name="password"
        rules={[
          { required: true, message: '请输入密码' },
          { min: 6, message: '密码至少6个字符' },
        ]}
      >
        <Input.Password prefix={<LockOutlined />} placeholder="密码" />
      </Form.Item>
      <Form.Item
        name="confirmPassword"
        dependencies={['password']}
        rules={[
          { required: true, message: '请确认密码' },
          ({ getFieldValue }) => ({
            validator(_, value) {
              if (!value || getFieldValue('password') === value) {
                return Promise.resolve();
              }
              return Promise.reject(new Error('两次输入的密码不一致'));
            },
          }),
        ]}
      >
        <Input.Password prefix={<LockOutlined />} placeholder="确认密码" />
      </Form.Item>
      <Form.Item>
        <Button type="primary" htmlType="submit" loading={isLoading} block>
          注册
        </Button>
      </Form.Item>
      <div style={{ textAlign: 'center' }}>
        已有账号？<Link to="/login">立即登录</Link>
      </div>
    </Form>
  );
};

export default RegisterPage;
