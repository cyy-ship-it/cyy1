import React, { useEffect, useState, useCallback } from 'react';
import {
  Table, Card, Button, Space, Tag, Select, Input, Typography, Modal, Form,
  InputNumber, message, Row, Col, Switch, Tooltip,
} from 'antd';
import { PlusOutlined, SearchOutlined, DeleteOutlined, EditOutlined, RobotOutlined } from '@ant-design/icons';
import { questionsApi } from '@/api/questions';
import type { Question, QuestionSearchParams } from '@/types';
import {
  SUBJECT_LABELS, SUBJECT_COLORS, DIFFICULTY_LABELS, DIFFICULTY_COLORS,
  QUESTION_TYPE_LABELS, SUBJECT_OPTIONS, GRADE_OPTIONS,
} from '@/utils/constants';
import { formatDate } from '@/utils/helpers';

const { Title } = Typography;
const { TextArea } = Input;

const QuestionsPage: React.FC = () => {
  const [questions, setQuestions] = useState<Question[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(20);
  const [filters, setFilters] = useState<QuestionSearchParams>({});
  const [modalVisible, setModalVisible] = useState(false);
  const [editingQuestion, setEditingQuestion] = useState<Question | null>(null);
  const [form] = Form.useForm();
  const [genModalVisible, setGenModalVisible] = useState(false);
  const [genForm] = Form.useForm();

  const fetchQuestions = useCallback(async () => {
    setLoading(true);
    try {
      const res = await questionsApi.search({ ...filters, page, page_size: pageSize });
      setQuestions(res.data.items);
      setTotal(res.data.total);
    } catch {
      // Error handled by interceptor
    } finally {
      setLoading(false);
    }
  }, [filters, page, pageSize]);

  useEffect(() => {
    fetchQuestions();
  }, [fetchQuestions]);

  const handleDelete = async (id: string) => {
    Modal.confirm({
      title: '确认删除',
      content: '删除后无法恢复，确定要删除这道题目吗？',
      okText: '删除',
      okType: 'danger',
      cancelText: '取消',
      onOk: async () => {
        try {
          await questionsApi.delete(id);
          message.success('删除成功');
          fetchQuestions();
        } catch {
          message.error('删除失败');
        }
      },
    });
  };

  const handleEdit = (question: Question) => {
    setEditingQuestion(question);
    form.setFieldsValue(question);
    setModalVisible(true);
  };

  const handleSave = async () => {
    try {
      const values = await form.validateFields();
      if (editingQuestion) {
        await questionsApi.update(editingQuestion.id, values);
        message.success('更新成功');
      } else {
        await questionsApi.create(values);
        message.success('创建成功');
      }
      setModalVisible(false);
      setEditingQuestion(null);
      form.resetFields();
      fetchQuestions();
    } catch {
      // validation error
    }
  };

  const handleGenerate = async () => {
    try {
      const values = await genForm.validateFields();
      await questionsApi.generate(values);
      message.success('AI 生成题目成功');
      setGenModalVisible(false);
      genForm.resetFields();
      fetchQuestions();
    } catch {
      // validation error
    }
  };

  const columns = [
    {
      title: '题目内容',
      dataIndex: 'content',
      key: 'content',
      ellipsis: true,
      width: 300,
      render: (text: string) => <Tooltip title={text}>{text}</Tooltip>,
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
      dataIndex: 'question_type',
      key: 'question_type',
      width: 80,
      render: (type: string) => QUESTION_TYPE_LABELS[type as keyof typeof QUESTION_TYPE_LABELS],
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
      title: '年级',
      dataIndex: 'grade',
      key: 'grade',
      width: 100,
    },
    {
      title: '分数',
      dataIndex: 'score',
      key: 'score',
      width: 60,
    },
    {
      title: '使用次数',
      dataIndex: 'usage_count',
      key: 'usage_count',
      width: 80,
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
      width: 120,
      render: (_: unknown, record: Question) => (
        <Space>
          <Button type="link" size="small" icon={<EditOutlined />} onClick={() => handleEdit(record)}>
            编辑
          </Button>
          <Button type="link" size="small" danger icon={<DeleteOutlined />} onClick={() => handleDelete(record.id)}>
            删除
          </Button>
        </Space>
      ),
    },
  ];

  return (
    <div>
      <Row justify="space-between" align="middle" style={{ marginBottom: 16 }}>
        <Title level={4} style={{ margin: 0 }}>题库管理</Title>
        <Space>
          <Button icon={<RobotOutlined />} onClick={() => setGenModalVisible(true)}>
            AI 生成
          </Button>
          <Button type="primary" icon={<PlusOutlined />} onClick={() => { setEditingQuestion(null); form.resetFields(); setModalVisible(true); }}>
            新建题目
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
              value={filters.subject}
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
              placeholder="题型"
              allowClear
              style={{ width: '100%' }}
              options={Object.entries(QUESTION_TYPE_LABELS).map(([v, l]) => ({ value: v, label: l }))}
              value={filters.question_type}
              onChange={(val) => setFilters({ ...filters, question_type: val, page: 1 })}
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
          <Col span={6}>
            <Input
              placeholder="搜索知识点/章节..."
              prefix={<SearchOutlined />}
              onChange={(e) => setFilters({ ...filters, chapter: e.target.value || undefined, page: 1 })}
            />
          </Col>
        </Row>
      </Card>

      <Card>
        <Table
          dataSource={questions}
          columns={columns}
          rowKey="id"
          loading={loading}
          pagination={{
            current: page,
            pageSize,
            total,
            showSizeChanger: true,
            showTotal: (t) => `共 ${t} 题`,
            onChange: (p, ps) => { setPage(p); setPageSize(ps); },
          }}
          scroll={{ x: 1100 }}
        />
      </Card>

      {/* Create/Edit Modal */}
      <Modal
        title={editingQuestion ? '编辑题目' : '新建题目'}
        open={modalVisible}
        onOk={handleSave}
        onCancel={() => { setModalVisible(false); setEditingQuestion(null); }}
        width={800}
      >
        <Form form={form} layout="vertical">
          <Row gutter={16}>
            <Col span={8}>
              <Form.Item name="subject" label="科目" rules={[{ required: true }]}>
                <Select options={SUBJECT_OPTIONS} />
              </Form.Item>
            </Col>
            <Col span={8}>
              <Form.Item name="question_type" label="题型" rules={[{ required: true }]}>
                <Select options={Object.entries(QUESTION_TYPE_LABELS).map(([v, l]) => ({ value: v, label: l }))} />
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
              <Form.Item name="score" label="分数">
                <InputNumber min={0.5} max={100} step={0.5} style={{ width: '100%' }} />
              </Form.Item>
            </Col>
          </Row>
          <Form.Item name="content" label="题目内容" rules={[{ required: true }]}>
            <TextArea rows={4} />
          </Form.Item>
          <Form.Item name="options" label="选项 (JSON格式)">
            <TextArea rows={3} placeholder='{"A": "选项A", "B": "选项B", "C": "选项C", "D": "选项D"}' />
          </Form.Item>
          <Form.Item name="answer" label="答案" rules={[{ required: true }]}>
            <TextArea rows={2} />
          </Form.Item>
          <Form.Item name="explanation" label="解析">
            <TextArea rows={3} />
          </Form.Item>
          <Form.Item name="chapter" label="章节">
            <Input />
          </Form.Item>
          <Form.Item name="is_public" label="公开" valuePropName="checked">
            <Switch />
          </Form.Item>
        </Form>
      </Modal>

      {/* AI Generate Modal */}
      <Modal
        title="AI 生成题目"
        open={genModalVisible}
        onOk={handleGenerate}
        onCancel={() => setGenModalVisible(false)}
      >
        <Form form={genForm} layout="vertical">
          <Form.Item name="subject" label="科目" rules={[{ required: true }]}>
            <Select options={SUBJECT_OPTIONS} />
          </Form.Item>
          <Form.Item name="grade" label="年级" rules={[{ required: true }]}>
            <Select options={GRADE_OPTIONS.map((g) => ({ value: g, label: g }))} />
          </Form.Item>
          <Form.Item name="difficulty" label="难度" rules={[{ required: true }]}>
            <Select options={Object.entries(DIFFICULTY_LABELS).map(([v, l]) => ({ value: v, label: l }))} />
          </Form.Item>
          <Form.Item name="count" label="生成数量" initialValue={5}>
            <InputNumber min={1} max={20} style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item name="chapter" label="章节">
            <Input />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default QuestionsPage;
