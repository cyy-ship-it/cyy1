import React, { useState, useRef, useEffect } from 'react';
import { Card, Typography, Input, Button, Space, Select, Spin, message, Avatar } from 'antd';
import { SendOutlined, RobotOutlined, UserOutlined, ClearOutlined } from '@ant-design/icons';
import { tutorApi } from '@/api/tutor';
import { SUBJECT_OPTIONS, GRADE_OPTIONS } from '@/utils/constants';

const { Title, Text } = Typography;
const { TextArea } = Input;

interface Message {
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
}

const TutorPage: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([
    {
      role: 'assistant',
      content: '你好！我是 AI 助教，可以帮你解答学习问题、讲解知识点、提供练习题。请问有什么可以帮助你的？',
      timestamp: new Date(),
    },
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [subject, setSubject] = useState<string | undefined>();
  const [grade, setGrade] = useState<string | undefined>();
  const [conversationId, setConversationId] = useState<string | undefined>();
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim()) return;

    const userMessage: Message = {
      role: 'user',
      content: input.trim(),
      timestamp: new Date(),
    };
    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const res = await tutorApi.chat({
        message: userMessage.content,
        subject,
        grade,
        conversation_id: conversationId,
      });

      const assistantMessage: Message = {
        role: 'assistant',
        content: res.data.reply,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, assistantMessage]);
      setConversationId(res.data.conversation_id);
    } catch {
      message.error('发送失败，请重试');
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleClear = () => {
    setMessages([
      {
        role: 'assistant',
        content: '对话已清空，有什么新问题吗？',
        timestamp: new Date(),
      },
    ]);
    setConversationId(undefined);
  };

  return (
    <div style={{ maxWidth: 900, margin: '0 auto' }}>
      <Title level={4} style={{ marginBottom: 16 }}>AI 助教</Title>

      <Card style={{ marginBottom: 16 }}>
        <Space wrap>
          <Select
            placeholder="选择科目（选填）"
            allowClear
            style={{ width: 150 }}
            options={SUBJECT_OPTIONS}
            value={subject}
            onChange={setSubject}
          />
          <Select
            placeholder="选择年级（选填）"
            allowClear
            style={{ width: 150 }}
            options={GRADE_OPTIONS.map((g) => ({ value: g, label: g }))}
            value={grade}
            onChange={setGrade}
          />
          <Button icon={<ClearOutlined />} onClick={handleClear}>
            清空对话
          </Button>
        </Space>
      </Card>

      <Card
        style={{
          height: 500,
          overflow: 'auto',
          marginBottom: 16,
          display: 'flex',
          flexDirection: 'column',
        }}
        bodyStyle={{ flex: 1, display: 'flex', flexDirection: 'column' }}
      >
        <div style={{ flex: 1 }}>
          {messages.map((msg, index) => (
            <div
              key={index}
              style={{
                display: 'flex',
                marginBottom: 16,
                justifyContent: msg.role === 'user' ? 'flex-end' : 'flex-start',
              }}
            >
              <div
                style={{
                  maxWidth: '70%',
                  display: 'flex',
                  flexDirection: msg.role === 'user' ? 'row-reverse' : 'row',
                  alignItems: 'flex-start',
                  gap: 8,
                }}
              >
                <Avatar
                  icon={msg.role === 'user' ? <UserOutlined /> : <RobotOutlined />}
                  style={{
                    backgroundColor: msg.role === 'user' ? '#1890ff' : '#52c41a',
                    flexShrink: 0,
                  }}
                />
                <div
                  style={{
                    padding: '8px 16px',
                    borderRadius: 12,
                    backgroundColor: msg.role === 'user' ? '#e6f7ff' : '#f6ffed',
                    border: `1px solid ${msg.role === 'user' ? '#91d5ff' : '#b7eb8f'}`,
                    whiteSpace: 'pre-wrap',
                    wordBreak: 'break-word',
                  }}
                >
                  <Text>{msg.content}</Text>
                </div>
              </div>
            </div>
          ))}
          {loading && (
            <div style={{ textAlign: 'center', padding: 16 }}>
              <Spin tip="AI 正在思考..." />
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>
      </Card>

      <Card>
        <Space.Compact style={{ width: '100%' }}>
          <TextArea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="输入你的问题，按 Enter 发送，Shift+Enter 换行"
            rows={2}
            disabled={loading}
          />
          <Button
            type="primary"
            icon={<SendOutlined />}
            onClick={handleSend}
            loading={loading}
            style={{ height: 52 }}
          >
            发送
          </Button>
        </Space.Compact>
      </Card>
    </div>
  );
};

export default TutorPage;
