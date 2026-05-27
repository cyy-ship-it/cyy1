import React, { useEffect, useState, useCallback } from 'react';
import { Table, Card, Tag, Typography, Space, Select, Input, Button, Modal, message, Switch } from 'antd';
import { SearchOutlined } from '@ant-design/icons';
import { usersApi } from '@/api/users';
import type { User } from '@/types';
import { ROLE_LABELS, GRADE_OPTIONS } from '@/utils/constants';
import { formatDate } from '@/utils/helpers';

const { Title } = Typography;

const UsersPage: React.FC = () => {
  const [users, setUsers] = useState<User[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(20);
  const [filters, setFilters] = useState<Record<string, unknown>>({});

  const fetchUsers = useCallback(async () => {
    setLoading(true);
    try {
      const res = await usersApi.list({ ...filters, page, page_size: pageSize });
      setUsers(res.data.items);
      setTotal(res.data.total);
    } catch {
      // handled by interceptor
    } finally {
      setLoading(false);
    }
  }, [filters, page, pageSize]);

  useEffect(() => {
    fetchUsers();
  }, [fetchUsers]);

  const handleToggleActive = (user: User) => {
    Modal.confirm({
      title: user.is_active ? '确认停用' : '确认启用',
      content: `确定要${user.is_active ? '停用' : '启用'}用户 "${user.username}" 吗？`,
      okText: '确认',
      cancelText: '取消',
      onOk: async () => {
        try {
          await usersApi.toggleActive(user.id);
          message.success(`${user.is_active ? '停用' : '启用'}成功`);
          fetchUsers();
        } catch {
          message.error('操作失败');
        }
      },
    });
  };

  const roleColorMap: Record<string, string> = {
    student: 'blue',
    teacher: 'green',
    admin: 'red',
  };

  const columns = [
    {
      title: '用户名',
      dataIndex: 'username',
      key: 'username',
      width: 120,
    },
    {
      title: '昵称',
      dataIndex: 'nickname',
      key: 'nickname',
      width: 120,
      render: (val: string | null) => val || '-',
    },
    {
      title: '邮箱',
      dataIndex: 'email',
      key: 'email',
      width: 200,
    },
    {
      title: '角色',
      dataIndex: 'role',
      key: 'role',
      width: 80,
      render: (role: string) => (
        <Tag color={roleColorMap[role] || 'default'}>
          {ROLE_LABELS[role as keyof typeof ROLE_LABELS] || role}
        </Tag>
      ),
    },
    {
      title: '年级',
      dataIndex: 'grade',
      key: 'grade',
      width: 100,
      render: (val: string | null) => val || '-',
    },
    {
      title: '状态',
      dataIndex: 'is_active',
      key: 'is_active',
      width: 80,
      render: (active: boolean) => (
        <Tag color={active ? 'success' : 'error'}>{active ? '正常' : '已停用'}</Tag>
      ),
    },
    {
      title: '注册时间',
      dataIndex: 'created_at',
      key: 'created_at',
      width: 150,
      render: (date: string) => formatDate(date),
    },
    {
      title: '操作',
      key: 'action',
      width: 100,
      render: (_: unknown, record: User) => (
        <Switch
          checked={record.is_active}
          checkedChildren="启用"
          unCheckedChildren="停用"
          onChange={() => handleToggleActive(record)}
        />
      ),
    },
  ];

  return (
    <div>
      <Title level={4} style={{ marginBottom: 16 }}>用户管理</Title>

      <Card style={{ marginBottom: 16 }}>
        <Space wrap>
          <Select
            placeholder="角色筛选"
            allowClear
            style={{ width: 120 }}
            options={[
              { value: 'student', label: '学生' },
              { value: 'teacher', label: '教师' },
              { value: 'admin', label: '管理员' },
            ]}
            value={filters.role as string}
            onChange={(val) => setFilters({ ...filters, role: val, page: 1 })}
          />
          <Select
            placeholder="年级筛选"
            allowClear
            style={{ width: 120 }}
            options={GRADE_OPTIONS.map((g) => ({ value: g, label: g }))}
            value={filters.grade as string}
            onChange={(val) => setFilters({ ...filters, grade: val, page: 1 })}
          />
          <Input
            placeholder="搜索用户名/邮箱..."
            prefix={<SearchOutlined />}
            style={{ width: 200 }}
            onChange={(e) => setFilters({ ...filters, search: e.target.value || undefined, page: 1 })}
          />
        </Space>
      </Card>

      <Card>
        <Table
          dataSource={users}
          columns={columns}
          rowKey="id"
          loading={loading}
          pagination={{
            current: page,
            pageSize,
            total,
            showSizeChanger: true,
            showTotal: (t) => `共 ${t} 个用户`,
            onChange: (p, ps) => { setPage(p); setPageSize(ps); },
          }}
          scroll={{ x: 900 }}
        />
      </Card>
    </div>
  );
};

export default UsersPage;
