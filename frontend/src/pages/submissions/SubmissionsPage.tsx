import React, { useEffect, useState, useCallback } from 'react';
import { Table, Card, Tag, Typography, Space, Tooltip } from 'antd';
import { submissionsApi } from '@/api/submissions';
import type { Submission } from '@/types';
import { formatDate, formatScore } from '@/utils/helpers';

const { Title } = Typography;

const SubmissionsPage: React.FC = () => {
  const [submissions, setSubmissions] = useState<Submission[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(20);

  const fetchSubmissions = useCallback(async () => {
    setLoading(true);
    try {
      const res = await submissionsApi.list({ page, page_size: pageSize });
      setSubmissions(res.data.items);
      setTotal(res.data.total);
    } catch {
      // handled by interceptor
    } finally {
      setLoading(false);
    }
  }, [page, pageSize]);

  useEffect(() => {
    fetchSubmissions();
  }, [fetchSubmissions]);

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
      title: '题目ID',
      dataIndex: 'question_id',
      key: 'question_id',
      ellipsis: true,
      width: 200,
      render: (id: string) => <Tooltip title={id}>{id.slice(0, 8)}...</Tooltip>,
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
      width: 120,
      render: (_: unknown, record: Submission) => {
        if (record.score === null || record.score === undefined) return '-';
        return `${record.score} / ${record.max_score} (${formatScore(record.score, record.max_score)})`;
      },
    },
    {
      title: '是否正确',
      dataIndex: 'is_correct',
      key: 'is_correct',
      width: 80,
      render: (val: boolean | null) => {
        if (val === null) return '-';
        return val ? <Tag color="success">正确</Tag> : <Tag color="error">错误</Tag>;
      },
    },
    {
      title: '提交时间',
      dataIndex: 'submitted_at',
      key: 'submitted_at',
      width: 160,
      render: (date: string) => formatDate(date),
    },
    {
      title: '批改时间',
      dataIndex: 'graded_at',
      key: 'graded_at',
      width: 160,
      render: (date: string | null) => date ? formatDate(date) : '-',
    },
    {
      title: '用时',
      dataIndex: 'time_spent_seconds',
      key: 'time_spent_seconds',
      width: 80,
      render: (seconds: number | null) => {
        if (!seconds) return '-';
        if (seconds < 60) return `${seconds}秒`;
        return `${Math.floor(seconds / 60)}分${seconds % 60}秒`;
      },
    },
  ];

  return (
    <div>
      <Title level={4} style={{ marginBottom: 16 }}>答题记录</Title>
      <Card>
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
            showTotal: (t) => `共 ${t} 条记录`,
            onChange: (p, ps) => { setPage(p); setPageSize(ps); },
          }}
          scroll={{ x: 900 }}
        />
      </Card>
    </div>
  );
};

export default SubmissionsPage;
