import React, { useEffect, useState, useCallback } from 'react';
import { Table, Card, Tag, Typography, Space, Tabs, Button, Modal, Input, InputNumber, Form, message, Tooltip } from 'antd';
import { CheckCircleOutlined, FormOutlined } from '@ant-design/icons';
import { gradingApi } from '@/api/grading';
import type { Submission } from '@/types';
import { formatDate } from '@/utils/helpers';

const { Title, Text } = Typography;
const { TextArea } = Input;

const GradingPage: React.FC = () => {
  const [submissions, setSubmissions] = useState<Submission[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(20);
  const [activeTab, setActiveTab] = useState('pending');
  const [gradeModalVisible, setGradeModalVisible] = useState(false);
  const [selectedSubmission, setSelectedSubmission] = useState<Submission | null>(null);
  const [form] = Form.useForm();

  const fetchSubmissions = useCallback(async () => {
    setLoading(true);
    try {
      const api = activeTab === 'pending' ? gradingApi.getPending : gradingApi.getSubmissions;
      const res = await api({ page, page_size: pageSize });
      setSubmissions(res.data.items);
      setTotal(res.data.total);
    } catch {
      // handled by interceptor
    } finally {
      setLoading(false);
    }
  }, [activeTab, page, pageSize]);

  useEffect(() => {
    fetchSubmissions();
  }, [fetchSubmissions]);

  const handleGrade = (submission: Submission) => {
    setSelectedSubmission(submission);
    form.setFieldsValue({
      score: submission.score || 0,
      feedback: submission.feedback || '',
    });
    setGradeModalVisible(true);
  };

  const handleGradeSubmit = async () => {
    if (!selectedSubmission) return;
    try {
      const values = await form.validateFields();
      await gradingApi.grade(selectedSubmission.id, values);
      message.success('批改成功');
      setGradeModalVisible(false);
      setSelectedSubmission(null);
      form.resetFields();
      fetchSubmissions();
    } catch {
      // validation error
    }
  };

  const statusColorMap: Record<string, string> = {
    pending: 'orange',
    graded: 'green',
    review_requested: 'red',
  };

  const statusLabelMap: Record<string, string> = {
    pending: '待批改',
    graded: '已批改',
    review_requested: '待复核',
  };

  const columns = [
    {
      title: '学生ID',
      dataIndex: 'student_id',
      key: 'student_id',
      ellipsis: true,
      width: 180,
      render: (id: string) => <Tooltip title={id}>{id.slice(0, 8)}...</Tooltip>,
    },
    {
      title: '题目ID',
      dataIndex: 'question_id',
      key: 'question_id',
      ellipsis: true,
      width: 180,
      render: (id: string) => <Tooltip title={id}>{id.slice(0, 8)}...</Tooltip>,
    },
    {
      title: '学生答案',
      dataIndex: 'student_answer',
      key: 'student_answer',
      ellipsis: true,
      width: 200,
      render: (answer: string) => (
        <Tooltip title={answer}>
          <Text style={{ maxWidth: 200 }} ellipsis>{answer}</Text>
        </Tooltip>
      ),
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 100,
      render: (status: string) => (
        <Tag color={statusColorMap[status] || 'default'}>
          {statusLabelMap[status] || status}
        </Tag>
      ),
    },
    {
      title: '得分',
      key: 'score',
      width: 100,
      render: (_: unknown, record: Submission) => {
        if (record.score === null || record.score === undefined) return '-';
        return `${record.score} / ${record.max_score}`;
      },
    },
    {
      title: '提交时间',
      dataIndex: 'submitted_at',
      key: 'submitted_at',
      width: 150,
      render: (date: string) => formatDate(date),
    },
    {
      title: '操作',
      key: 'action',
      width: 100,
      render: (_: unknown, record: Submission) => (
        <Button
          type="link"
          icon={<FormOutlined />}
          onClick={() => handleGrade(record)}
          disabled={record.status === 'graded'}
        >
          批改
        </Button>
      ),
    },
  ];

  return (
    <div>
      <Title level={4} style={{ marginBottom: 16 }}>批改管理</Title>

      <Card>
        <Tabs
          activeKey={activeTab}
          onChange={(key) => { setActiveTab(key); setPage(1); }}
          items={[
            { key: 'pending', label: '待批改' },
            { key: 'all', label: '全部' },
          ]}
        />
        <Table
          dataSource={submissions}
          columns={columns}
          rowKey="id"
          loading={loading}
          pagination={{
            current: page,
            pageSize,
            total,
            showSizeChanger: true,
            showTotal: (t) => `共 ${t} 条`,
            onChange: (p, ps) => { setPage(p); setPageSize(ps); },
          }}
          scroll={{ x: 1000 }}
        />
      </Card>

      <Modal
        title="手动批改"
        open={gradeModalVisible}
        onOk={handleGradeSubmit}
        onCancel={() => { setGradeModalVisible(false); setSelectedSubmission(null); }}
        width={600}
      >
        {selectedSubmission && (
          <div style={{ marginBottom: 16 }}>
            <Text strong>学生答案：</Text>
            <Card size="small" style={{ marginTop: 8, backgroundColor: '#fafafa' }}>
              <Text>{selectedSubmission.student_answer}</Text>
            </Card>
          </div>
        )}
        <Form form={form} layout="vertical">
          <Form.Item
            name="score"
            label="得分"
            rules={[
              { required: true, message: '请输入分数' },
              { type: 'number', min: 0, message: '分数不能为负' },
            ]}
          >
            <InputNumber
              min={0}
              max={selectedSubmission?.max_score || 100}
              step={0.5}
              style={{ width: '100%' }}
            />
          </Form.Item>
          <Form.Item name="feedback" label="评语">
            <TextArea rows={4} placeholder="输入评语..." />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default GradingPage;
