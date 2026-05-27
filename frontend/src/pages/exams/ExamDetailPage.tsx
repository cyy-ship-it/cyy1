import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Card, Typography, Spin, Tag, Button, Space, Descriptions, List, message } from 'antd';
import { ArrowLeftOutlined, PlayCircleOutlined, DownloadOutlined } from '@ant-design/icons';
import { examsApi } from '@/api/exams';
import { exportsApi } from '@/api/exports';
import type { ExamDetail } from '@/types';
import {
  SUBJECT_LABELS, SUBJECT_COLORS, DIFFICULTY_LABELS, DIFFICULTY_COLORS,
  EXAM_TYPE_LABELS, EXAM_STATUS_LABELS, EXAM_STATUS_COLORS,
} from '@/utils/constants';
import { formatDate, downloadBlob } from '@/utils/helpers';

const { Title, Text, Paragraph } = Typography;

const ExamDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [exam, setExam] = useState<ExamDetail | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!id) return;
    const fetchExam = async () => {
      try {
        const res = await examsApi.getById(id);
        setExam(res.data);
      } catch {
        message.error('获取试卷详情失败');
      } finally {
        setLoading(false);
      }
    };
    fetchExam();
  }, [id]);

  const handleExportResults = async () => {
    if (!id) return;
    try {
      const blob = await exportsApi.downloadExamResults(id);
      downloadBlob(blob, `exam_${id}_results.csv`);
      message.success('导出成功');
    } catch {
      message.error('导出失败');
    }
  };

  if (loading) {
    return <div style={{ textAlign: 'center', padding: 100 }}><Spin size="large" /></div>;
  }

  if (!exam) {
    return <div style={{ textAlign: 'center', padding: 100 }}><Text type="secondary">试卷不存在</Text></div>;
  }

  return (
    <div>
      <Space style={{ marginBottom: 16 }}>
        <Button icon={<ArrowLeftOutlined />} onClick={() => navigate('/exams')}>返回</Button>
      </Space>

      <Card>
        <Title level={4}>{exam.title}</Title>
        {exam.description && <Paragraph type="secondary">{exam.description}</Paragraph>}

        <Descriptions column={4} style={{ marginTop: 16 }}>
          <Descriptions.Item label="科目">
            <Tag color={SUBJECT_COLORS[exam.subject]}>{SUBJECT_LABELS[exam.subject]}</Tag>
          </Descriptions.Item>
          <Descriptions.Item label="类型">{EXAM_TYPE_LABELS[exam.exam_type]}</Descriptions.Item>
          <Descriptions.Item label="状态">
            <Tag color={EXAM_STATUS_COLORS[exam.status]}>{EXAM_STATUS_LABELS[exam.status]}</Tag>
          </Descriptions.Item>
          <Descriptions.Item label="难度">
            <Tag color={DIFFICULTY_COLORS[exam.difficulty]}>{DIFFICULTY_LABELS[exam.difficulty]}</Tag>
          </Descriptions.Item>
          <Descriptions.Item label="年级">{exam.grade}</Descriptions.Item>
          <Descriptions.Item label="题目数量">{exam.question_count} 题</Descriptions.Item>
          <Descriptions.Item label="总分">{exam.total_score} 分</Descriptions.Item>
          <Descriptions.Item label="时间限制">
            {exam.time_limit_minutes ? `${exam.time_limit_minutes} 分钟` : '无限制'}
          </Descriptions.Item>
          <Descriptions.Item label="创建时间">{formatDate(exam.created_at)}</Descriptions.Item>
          {exam.published_at && (
            <Descriptions.Item label="发布时间">{formatDate(exam.published_at)}</Descriptions.Item>
          )}
        </Descriptions>

        <Space style={{ marginTop: 16 }}>
          {exam.status === 'published' && (
            <Button type="primary" icon={<PlayCircleOutlined />} onClick={() => navigate(`/exams/${id}/take`)}>
              开始作答
            </Button>
          )}
          <Button icon={<DownloadOutlined />} onClick={handleExportResults}>
            导出成绩
          </Button>
        </Space>
      </Card>

      <Card title={`题目列表 (${exam.questions.length} 题)`} style={{ marginTop: 16 }}>
        <List
          dataSource={exam.questions}
          renderItem={(question, index) => (
            <List.Item>
              <List.Item.Meta
                title={
                  <Space>
                    <Text strong>第 {index + 1} 题</Text>
                    <Tag>{question.question_type}</Tag>
                    <Tag color={DIFFICULTY_COLORS[question.difficulty]}>
                      {DIFFICULTY_LABELS[question.difficulty]}
                    </Tag>
                    <Text type="secondary">{question.score} 分</Text>
                  </Space>
                }
                description={
                  <div>
                    <Paragraph>{question.content}</Paragraph>
                    {question.options && (
                      <div style={{ paddingLeft: 16 }}>
                        {Object.entries(question.options).map(([key, value]) => (
                          <div key={key}>{key}. {value}</div>
                        ))}
                      </div>
                    )}
                  </div>
                }
              />
            </List.Item>
          )}
        />
      </Card>
    </div>
  );
};

export default ExamDetailPage;
