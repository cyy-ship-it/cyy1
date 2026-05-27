import React, { useEffect, useState } from 'react';
import { Row, Col, Card, Statistic, Typography, Spin, List, Tag, Space } from 'antd';
import {
  BookOutlined,
  CheckCircleOutlined,
  ClockCircleOutlined,
  FireOutlined,
  ArrowUpOutlined,
} from '@ant-design/icons';
import { useAuthStore } from '@/hooks/useAuthStore';
import { analyticsApi } from '@/api/analytics';
import { examsApi } from '@/api/exams';
import { submissionsApi } from '@/api/submissions';
import type { StudentAnalytics, Exam } from '@/types';
import { SUBJECT_LABELS, SUBJECT_COLORS, EXAM_STATUS_LABELS, EXAM_STATUS_COLORS } from '@/utils/constants';
import { formatRelativeTime } from '@/utils/helpers';

const { Title, Text } = Typography;

const DashboardPage: React.FC = () => {
  const { user } = useAuthStore();
  const [analytics, setAnalytics] = useState<StudentAnalytics | null>(null);
  const [recentExams, setRecentExams] = useState<Exam[]>([]);
  const [recentSubmissions, setRecentSubmissions] = useState<unknown[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [analyticsRes, examsRes] = await Promise.all([
          analyticsApi.getStudentAnalytics(),
          examsApi.list({ page_size: 5 }),
        ]);
        setAnalytics(analyticsRes.data);
        setRecentExams(examsRes.data.items);
      } catch {
        // Silently fail for dashboard
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, []);

  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: 100 }}>
        <Spin size="large" />
      </div>
    );
  }

  return (
    <div>
      <Title level={4} style={{ marginBottom: 24 }}>
        欢迎回来，{user?.nickname || user?.username}
      </Title>

      <Row gutter={[16, 16]}>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="总答题数"
              value={analytics?.total_questions_answered || 0}
              prefix={<BookOutlined />}
              suffix="题"
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="正确率"
              value={((analytics?.overall_correct_rate || 0) * 100).toFixed(1)}
              prefix={<CheckCircleOutlined />}
              suffix="%"
              valueStyle={{ color: (analytics?.overall_correct_rate || 0) >= 0.6 ? '#3f8600' : '#cf1322' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="学习时长"
              value={Math.round(analytics?.total_time_spent_minutes || 0)}
              prefix={<ClockCircleOutlined />}
              suffix="分钟"
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="连续学习"
              value={analytics?.streak_days || 0}
              prefix={<FireOutlined />}
              suffix="天"
              valueStyle={{ color: '#cf1322' }}
            />
          </Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]} style={{ marginTop: 24 }}>
        <Col xs={24} lg={12}>
          <Card title="学习科目概览">
            {analytics?.subjects && analytics.subjects.length > 0 ? (
              <List
                dataSource={analytics.subjects}
                renderItem={(subject) => (
                  <List.Item>
                    <List.Item.Meta
                      title={
                        <Space>
                          <Tag color={SUBJECT_COLORS[subject.subject as keyof typeof SUBJECT_COLORS]}>
                            {SUBJECT_LABELS[subject.subject as keyof typeof SUBJECT_LABELS] || subject.subject}
                          </Tag>
                          <Text>{subject.total_questions_answered} 题</Text>
                        </Space>
                      }
                      description={
                        <Space>
                          <Text type="success">正确率: {(subject.correct_rate * 100).toFixed(1)}%</Text>
                          <Text type="secondary">|</Text>
                          <Text type="secondary">平均分: {subject.average_score.toFixed(1)}</Text>
                          <Text type="secondary">|</Text>
                          <Text type="secondary">时长: {subject.total_time_spent_minutes.toFixed(0)}分钟</Text>
                        </Space>
                      }
                    />
                  </List.Item>
                )}
              />
            ) : (
              <Text type="secondary">暂无学习数据，开始答题吧！</Text>
            )}
          </Card>
        </Col>
        <Col xs={24} lg={12}>
          <Card title="最近试卷">
            {recentExams.length > 0 ? (
              <List
                dataSource={recentExams}
                renderItem={(exam) => (
                  <List.Item>
                    <List.Item.Meta
                      title={
                        <Space>
                          <Tag color={SUBJECT_COLORS[exam.subject]}>{SUBJECT_LABELS[exam.subject]}</Tag>
                          {exam.title}
                        </Space>
                      }
                      description={
                        <Space>
                          <Tag color={EXAM_STATUS_COLORS[exam.status]}>
                            {EXAM_STATUS_LABELS[exam.status]}
                          </Tag>
                          <Text type="secondary">{exam.question_count} 题</Text>
                          <Text type="secondary">|</Text>
                          <Text type="secondary">{formatRelativeTime(exam.created_at)}</Text>
                        </Space>
                      }
                    />
                  </List.Item>
                )}
              />
            ) : (
              <Text type="secondary">暂无试卷</Text>
            )}
          </Card>
        </Col>
      </Row>

      {analytics?.weak_points && analytics.weak_points.length > 0 && (
        <Card title="薄弱知识点" style={{ marginTop: 16 }}>
          <Space wrap>
            {analytics.weak_points.map((wp) => (
              <Tag key={wp.knowledge_point} color="red">
                {wp.knowledge_point} ({(wp.mastery_level * 100).toFixed(0)}%)
              </Tag>
            ))}
          </Space>
        </Card>
      )}
    </div>
  );
};

export default DashboardPage;
