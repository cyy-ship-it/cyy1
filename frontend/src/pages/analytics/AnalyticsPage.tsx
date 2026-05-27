import React, { useEffect, useState } from 'react';
import { Card, Typography, Row, Col, Statistic, Spin, Select, Space, Tag, List } from 'antd';
import { BookOutlined, CheckCircleOutlined, ClockCircleOutlined, FireOutlined } from '@ant-design/icons';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip as RechartsTooltip, ResponsiveContainer, PieChart, Pie, Cell, Legend } from 'recharts';
import { analyticsApi } from '@/api/analytics';
import type { StudentAnalytics, LearningTrendPoint } from '@/types';
import { SUBJECT_LABELS, SUBJECT_COLORS } from '@/utils/constants';

const { Title, Text } = Typography;

const AnalyticsPage: React.FC = () => {
  const [analytics, setAnalytics] = useState<StudentAnalytics | null>(null);
  const [trendData, setTrendData] = useState<LearningTrendPoint[]>([]);
  const [loading, setLoading] = useState(true);
  const [period, setPeriod] = useState('week');

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      try {
        const [analyticsRes, trendRes] = await Promise.all([
          analyticsApi.getStudentAnalytics(),
          analyticsApi.getLearningTrend({ period }),
        ]);
        setAnalytics(analyticsRes.data);
        setTrendData(trendRes.data.data);
      } catch {
        // handled by interceptor
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [period]);

  if (loading) {
    return <div style={{ textAlign: 'center', padding: 100 }}><Spin size="large" /></div>;
  }

  const subjectPieData = analytics?.subjects.map((s) => ({
    name: SUBJECT_LABELS[s.subject as keyof typeof SUBJECT_LABELS] || s.subject,
    value: s.total_questions_answered,
    color: SUBJECT_COLORS[s.subject as keyof typeof SUBJECT_COLORS] || '#8884d8',
  })) || [];

  return (
    <div>
      <Title level={4} style={{ marginBottom: 16 }}>学习分析</Title>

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

      <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
        <Col xs={24} lg={12}>
          <Card title="科目分布">
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={subjectPieData}
                  cx="50%"
                  cy="50%"
                  outerRadius={100}
                  dataKey="value"
                  label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                >
                  {subjectPieData.map((entry, index) => (
                    <Cell key={index} fill={entry.color} />
                  ))}
                </Pie>
                <Legend />
                <RechartsTooltip />
              </PieChart>
            </ResponsiveContainer>
          </Card>
        </Col>
        <Col xs={24} lg={12}>
          <Card
            title="学习趋势"
            extra={
              <Select value={period} onChange={setPeriod} style={{ width: 100 }}>
                <Select.Option value="week">本周</Select.Option>
                <Select.Option value="month">本月</Select.Option>
                <Select.Option value="year">全年</Select.Option>
              </Select>
            }
          >
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={trendData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis yAxisId="left" />
                <YAxis yAxisId="right" orientation="right" />
                <RechartsTooltip />
                <Bar yAxisId="left" dataKey="questions_answered" fill="#1890ff" name="答题数" />
                <Bar yAxisId="right" dataKey="correct_rate" fill="#52c41a" name="正确率" />
              </BarChart>
            </ResponsiveContainer>
          </Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
        <Col xs={24} lg={12}>
          <Card title="薄弱知识点">
            {analytics?.weak_points && analytics.weak_points.length > 0 ? (
              <List
                dataSource={analytics.weak_points}
                renderItem={(wp) => (
                  <List.Item>
                    <List.Item.Meta
                      title={wp.knowledge_point}
                      description={
                        <Space>
                          <Text type="danger">掌握度: {(wp.mastery_level * 100).toFixed(1)}%</Text>
                          <Text type="secondary">|</Text>
                          <Text>答题: {wp.total_attempts} 次</Text>
                          <Text type="secondary">|</Text>
                          <Text>正确: {wp.correct_attempts} 次</Text>
                        </Space>
                      }
                    />
                  </List.Item>
                )}
              />
            ) : (
              <Text type="secondary">暂无薄弱知识点</Text>
            )}
          </Card>
        </Col>
        <Col xs={24} lg={12}>
          <Card title="优势知识点">
            {analytics?.strong_points && analytics.strong_points.length > 0 ? (
              <List
                dataSource={analytics.strong_points}
                renderItem={(sp) => (
                  <List.Item>
                    <List.Item.Meta
                      title={sp.knowledge_point}
                      description={
                        <Space>
                          <Text type="success">掌握度: {(sp.mastery_level * 100).toFixed(1)}%</Text>
                          <Text type="secondary">|</Text>
                          <Text>答题: {sp.total_attempts} 次</Text>
                          <Text type="secondary">|</Text>
                          <Text>正确: {sp.correct_attempts} 次</Text>
                        </Space>
                      }
                    />
                  </List.Item>
                )}
              />
            ) : (
              <Text type="secondary">暂无数据</Text>
            )}
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default AnalyticsPage;
