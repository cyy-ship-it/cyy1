import React, { useEffect, useState, useCallback } from 'react';
import {
  Table, Card, Button, Space, Tag, Select, Typography, Modal, Form, Input,
  InputNumber, message, Row, Col, Tooltip,
} from 'antd';
import { PlusOutlined, DeleteOutlined, EditOutlined, RobotOutlined, EyeOutlined, StopOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { examsApi } from '@/api/exams';
import type { Exam } from '@/types';
import {
  SUBJECT_LABELS, SUBJECT_COLORS, DIFFICULTY_LABELS, DIFFICULTY_COLORS,
  EXAM_TYPE_LABELS, EXAM_STATUS_LABELS, EXAM_STATUS_COLORS, SUBJECT_OPTIONS, GRADE_OPTIONS,
} from '@/utils/constants';
import { formatDate } from '@/utils/helpers';

const { Title } = Typography;

const ExamsPage: React.FC = () => {
  const navigate = useNavigate();
  const [exams, setExams] = useState<Exam[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(20);
  const [filters, setFilters] = useState<Record<string, unknown>>({});
  const [createModalVisible, setCreateModalVisible] = useState(false);
  const [form] = Form.useForm();

  const fetchExams = useCallback(async () => {
    setLoading(true);
    try {
      const res = await examsApi.list({ ...filters, page, page_size: pageSize });
      setExams(res.data.items);
      setTotal(res.data.total);
    } catch {
      // handled by interceptor
    } finally {
      setLoading(false);
    }
  }, [filters, page, pageSize]);

  useEffect(() => {
    fetchExams();
  }, [fetchExams]);

  const handleDelete = (id: string) => {
    Modal.confirm({
      title: '确认删除',
      content: '删除后无法恢复，确定要删除此试卷吗？',
      okText: '删除',
      okType: 'danger',
      cancelText: '取消',
      onOk: async () => {
        try {
          await examsApi.delete(id);
          message.success('删除成功');
          fetchExams();
        } catch {
          message.error('删除失败');
        }
      },
    });
  };

  const handleClose = (id: string) => {
    Modal.confirm({
      title: '确认关闭',
      content: '关闭后学生将无法继续作答，确定要关闭吗？',
      okText: '关闭',
      cancelText: '取消',
      onOk: async () => {
        try {
          await examsApi.close(id);
          message.success('已关闭');
          fetchExams();
        } catch {
          message.error('关闭失败');
        }
      },
    });
  };

  const handleCreate = async () => {
    try {
      const values = await form.validateFields();
      await examsApi.create(values);
      message.success('创建成功');
      setCreateModalVisible(false);
      form.resetFields();
      fetchExams();
    } catch {
      // validation error
    }
  };

  const columns = [
    {
      title: '标题',
      dataIndex: 'title',
      key: 'title',
      ellipsis: true,
      render: (text: string, record: Exam) => (
        <a onClick={() => navigate(`/exams/${record.id}`)}>{text}</a>
      ),
    },
    {
      title: '科目',
      dataIndex: 'subject',
      key: 'subject',
      width: 80,
      render: (subject: string) => (
        <Tag color={SUBJECT_COLORS[subject as keyof typeof SUBJECT_COLORS]}>
          {SUBJECT_LABELS[subject as keyof typeof SUBJECT_LABELS]}
        </Tag>
      ),
    },
    {
      title: '类型',
      dataIndex: 'exam_type',
      key: 'exam_type',
      width: 80,
      render: (type: string) => EXAM_TYPE_LABELS[type as keyof typeof EXAM_TYPE_LABELS],
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 80,
      render: (status: string) => (
        <Tag color={EXAM_STATUS_COLORS[status as keyof typeof EXAM_STATUS_COLORS]}>
          {EXAM_STATUS_LABELS[status as keyof typeof EXAM_STATUS_LABELS]}
        </Tag>
      ),
    },
    {
      title: '难度',
      dataIndex: 'difficulty',
      key: 'difficulty',
      width: 70,
      render: (diff: string) => (
        <Tag color={DIFFICULTY_COLORS[diff as keyof typeof DIFFICULTY_COLORS]}>
          {DIFFICULTY_LABELS[diff as keyof typeof DIFFICULTY_LABELS]}
        </Tag>
      ),
    },
    {
      title: '题数',
      dataIndex: 'question_count',
      key: 'question_count',
      width: 60,
    },
    {
      title: '总分',
      dataIndex: 'total_score',
      key: 'total_score',
      width: 70,
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      key: 'created_at',
      width: 150,
      render: (date: string) => formatDate(date),
    },
    {
      title: '操作',
      key: 'action',
      width: 200,
      render: (_: unknown, record: Exam) => (
        <Space>
          <Button type="link" size="small" icon={<EyeOutlined />} onClick={() => navigate(`/exams/${record.id}`)}>
            查看
          </Button>
          {record.status === 'draft' && (
            <>
              <Button type="link" size="small" icon={<EditOutlined />} onClick={() => navigate(`/exams/${record.id}/edit`)}>
                编辑
              </Button>
              <Button type="link" size="small" danger icon={<DeleteOutlined />} onClick={() => handleDelete(record.id)}>
                删除
              </Button>
            </>
          )}
          {record.status === 'published' && (
            <Button type="link" size="small" icon={<StopOutlined />} onClick={() => handleClose(record.id)}>
              关闭
            </Button>
          )}
        </Space>
      ),
    },
  ];

  return (
    <div>
      <Row justify="space-between" align="middle" style={{ marginBottom: 16 }}>
        <Title level={4} style={{ margin: 0 }}>试卷管理</Title>
        <Space>
          <Button icon={<RobotOutlined />} onClick={() => navigate('/exams/generate')}>
            AI 组卷
          </Button>
          <Button type="primary" icon={<PlusOutlined />} onClick={() => setCreateModalVisible(true)}>
            新建试卷
          </Button>
        </Space>
      </Row>

      <Card style={{ marginBottom: 16 }}>
        <Row gutter={[16, 16]}>
          <Col span={6}>
            <Select
              placeholder="选择科目"
              allowClear
              style={{ width: '100%' }}
              options={SUBJECT_OPTIONS}
              value={filters.subject as string}
              onChange={(val) => setFilters({ ...filters, subject: val, page: 1 })}
            />
          </Col>
          <Col span={4}>
            <Select
              placeholder="难度"
              allowClear
              style={{ width: '100%' }}
              options={Object.entries(DIFFICULTY_LABELS).map(([v, l]) => ({ value: v, label: l }))}
              value={filters.difficulty}
              onChange={(val) => setFilters({ ...filters, difficulty: val, page: 1 })}
            />
          </Col>
          <Col span={4}>
            <Select
              placeholder="状态"
              allowClear
              style={{ width: '100%' }}
              options={Object.entries(EXAM_STATUS_LABELS).map(([v, l]) => ({ value: v, label: l }))}
              value={filters.status}
              onChange={(val) => setFilters({ ...filters, status: val, page: 1 })}
            />
          </Col>
          <Col span={4}>
            <Select
              placeholder="年级"
              allowClear
              style={{ width: '100%' }}
              options={GRADE_OPTIONS.map((g) => ({ value: g, label: g }))}
              value={filters.grade}
              onChange={(val) => setFilters({ ...filters, grade: val, page: 1 })}
            />
          </Col>
        </Row>
      </Card>

      <Card>
        <Table
          dataSource={exams}
          columns={columns}
          rowKey="id"
          loading={loading}
          pagination={{
            current: page,
            pageSize,
            total,
            showSizeChanger: true,
            showTotal: (t) => `共 ${t} 份试卷`,
            onChange: (p, ps) => { setPage(p); setPageSize(ps); },
          }}
          scroll={{ x: 1000 }}
        />
      </Card>

      <Modal
        title="新建试卷"
        open={createModalVisible}
        onOk={handleCreate}
        onCancel={() => { setCreateModalVisible(false); form.resetFields(); }}
        width={600}
      >
        <Form form={form} layout="vertical">
          <Form.Item name="title" label="试卷标题" rules={[{ required: true }]}>
            <Input />
          </Form.Item>
          <Form.Item name="description" label="描述">
            <Input.TextArea rows={2} />
          </Form.Item>
          <Row gutter={16}>
            <Col span={8}>
              <Form.Item name="subject" label="科目" rules={[{ required: true }]}>
                <Select options={SUBJECT_OPTIONS} />
              </Form.Item>
            </Col>
            <Col span={8}>
              <Form.Item name="exam_type" label="类型" rules={[{ required: true }]}>
                <Select options={Object.entries(EXAM_TYPE_LABELS).map(([v, l]) => ({ value: v, label: l }))} />
              </Form.Item>
            </Col>
            <Col span={8}>
              <Form.Item name="difficulty" label="难度" rules={[{ required: true }]}>
                <Select options={Object.entries(DIFFICULTY_LABELS).map(([v, l]) => ({ value: v, label: l }))} />
              </Form.Item>
            </Col>
          </Row>
          <Row gutter={16}>
            <Col span={12}>
              <Form.Item name="grade" label="年级" rules={[{ required: true }]}>
                <Select options={GRADE_OPTIONS.map((g) => ({ value: g, label: g }))} />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item name="total_score" label="总分" initialValue={100}>
                <InputNumber min={1} max={1000} style={{ width: '100%' }} />
              </Form.Item>
            </Col>
          </Row>
          <Form.Item name="time_limit_minutes" label="时间限制（分钟）">
            <InputNumber min={1} max={300} style={{ width: '100%' }} />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default ExamsPage;
