import React, { useEffect, useState, useCallback } from 'react';
import { Card, List, Tag, Typography, Button, Space, Empty, Spin, message } from 'antd';
import { CheckOutlined, BellOutlined } from '@ant-design/icons';
import { notificationsApi } from '@/api/notifications';
import type { Notification } from '@/types';
import { formatRelativeTime } from '@/utils/helpers';

const { Title, Text, Paragraph } = Typography;

const NotificationsPage: React.FC = () => {
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchNotifications = useCallback(async () => {
    setLoading(true);
    try {
      const res = await notificationsApi.list();
      setNotifications(res.data);
    } catch {
      // handled by interceptor
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchNotifications();
  }, [fetchNotifications]);

  const handleMarkRead = async (id: string) => {
    try {
      await notificationsApi.markRead(id);
      setNotifications((prev) =>
        prev.map((n) => (n.id === id ? { ...n, is_read: true } : n)),
      );
    } catch {
      message.error('操作失败');
    }
  };

  const handleMarkAllRead = async () => {
    try {
      await notificationsApi.markAllRead();
      setNotifications((prev) => prev.map((n) => ({ ...n, is_read: true })));
      message.success('已全部标记为已读');
    } catch {
      message.error('操作失败');
    }
  };

  const unreadCount = notifications.filter((n) => !n.is_read).length;

  const typeColorMap: Record<string, string> = {
    grading: 'blue',
    exam: 'green',
    system: 'orange',
  };

  const typeLabelMap: Record<string, string> = {
    grading: '批改',
    exam: '考试',
    system: '系统',
  };

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
        <Title level={4} style={{ margin: 0 }}>
          通知中心
          {unreadCount > 0 && (
            <Tag color="red" style={{ marginLeft: 8 }}>{unreadCount} 条未读</Tag>
          )}
        </Title>
        {unreadCount > 0 && (
          <Button icon={<CheckOutlined />} onClick={handleMarkAllRead}>
            全部标记已读
          </Button>
        )}
      </div>

      <Card>
        {loading ? (
          <div style={{ textAlign: 'center', padding: 60 }}>
            <Spin size="large" />
          </div>
        ) : notifications.length === 0 ? (
          <Empty
            image={<BellOutlined style={{ fontSize: 48, color: '#d9d9d9' }} />}
            description="暂无通知"
          />
        ) : (
          <List
            dataSource={notifications}
            renderItem={(item) => (
              <List.Item
                actions={
                  item.is_read
                    ? []
                    : [
                        <Button
                          type="link"
                          size="small"
                          onClick={() => handleMarkRead(item.id)}
                        >
                          标记已读
                        </Button>,
                      ]
                }
                style={{
                  backgroundColor: item.is_read ? 'transparent' : '#e6f7ff',
                  padding: '12px 16px',
                  borderRadius: 4,
                  marginBottom: 4,
                }}
              >
                <List.Item.Meta
                  title={
                    <Space>
                      {!item.is_read && (
                        <span
                          style={{
                            display: 'inline-block',
                            width: 8,
                            height: 8,
                            borderRadius: '50%',
                            backgroundColor: '#1890ff',
                          }}
                        />
                      )}
                      <Tag color={typeColorMap[item.notification_type] || 'default'}>
                        {typeLabelMap[item.notification_type] || item.notification_type}
                      </Tag>
                      <Text strong>{item.title}</Text>
                      <Text type="secondary" style={{ fontSize: 12 }}>
                        {formatRelativeTime(item.created_at)}
                      </Text>
                    </Space>
                  }
                  description={<Paragraph style={{ margin: 0 }}>{item.content}</Paragraph>}
                />
              </List.Item>
            )}
          />
        )}
      </Card>
    </div>
  );
};

export default NotificationsPage;
