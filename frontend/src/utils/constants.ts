import { Subject, Difficulty, QuestionType, ExamType, ExamStatus, UserRole } from '@/types';

/** Subject display labels (Chinese) */
export const SUBJECT_LABELS: Record<Subject, string> = {
  [Subject.MATH]: '数学',
  [Subject.CHINESE]: '语文',
  [Subject.ENGLISH]: '英语',
  [Subject.PHYSICS]: '物理',
  [Subject.CHEMISTRY]: '化学',
  [Subject.BIOLOGY]: '生物',
  [Subject.HISTORY]: '历史',
  [Subject.GEOGRAPHY]: '地理',
  [Subject.POLITICS]: '政治',
};

/** Subject color mapping */
export const SUBJECT_COLORS: Record<Subject, string> = {
  [Subject.MATH]: '#f5222d',
  [Subject.CHINESE]: '#fa8c16',
  [Subject.ENGLISH]: '#1890ff',
  [Subject.PHYSICS]: '#722ed1',
  [Subject.CHEMISTRY]: '#13c2c2',
  [Subject.BIOLOGY]: '#52c41a',
  [Subject.HISTORY]: '#eb2f96',
  [Subject.GEOGRAPHY]: '#faad14',
  [Subject.POLITICS]: '#2f54eb',
};

/** Difficulty display labels */
export const DIFFICULTY_LABELS: Record<Difficulty, string> = {
  [Difficulty.EASY]: '简单',
  [Difficulty.MEDIUM]: '中等',
  [Difficulty.HARD]: '困难',
  [Difficulty.COMPETITION]: '竞赛',
};

/** Difficulty colors */
export const DIFFICULTY_COLORS: Record<Difficulty, string> = {
  [Difficulty.EASY]: '#52c41a',
  [Difficulty.MEDIUM]: '#faad14',
  [Difficulty.HARD]: '#f5222d',
  [Difficulty.COMPETITION]: '#eb2f96',
};

/** Question type display labels */
export const QUESTION_TYPE_LABELS: Record<QuestionType, string> = {
  [QuestionType.SINGLE_CHOICE]: '单选题',
  [QuestionType.MULTIPLE_CHOICE]: '多选题',
  [QuestionType.TRUE_FALSE]: '判断题',
  [QuestionType.FILL_BLANK]: '填空题',
  [QuestionType.SHORT_ANSWER]: '简答题',
  [QuestionType.ESSAY]: '论述题',
};

/** Exam type display labels */
export const EXAM_TYPE_LABELS: Record<ExamType, string> = {
  [ExamType.PRACTICE]: '练习',
  [ExamType.QUIZ]: '测验',
  [ExamType.HOMEWORK]: '作业',
  [ExamType.EXAM]: '考试',
  [ExamType.CUSTOM]: '自定义',
};

/** Exam status display labels */
export const EXAM_STATUS_LABELS: Record<ExamStatus, string> = {
  [ExamStatus.DRAFT]: '草稿',
  [ExamStatus.PUBLISHED]: '已发布',
  [ExamStatus.CLOSED]: '已结束',
};

/** Exam status colors */
export const EXAM_STATUS_COLORS: Record<ExamStatus, string> = {
  [ExamStatus.DRAFT]: '#8c8c8c',
  [ExamStatus.PUBLISHED]: '#1890ff',
  [ExamStatus.CLOSED]: '#f5222d',
};

/** User role display labels */
export const ROLE_LABELS: Record<UserRole, string> = {
  [UserRole.STUDENT]: '学生',
  [UserRole.TEACHER]: '教师',
  [UserRole.ADMIN]: '管理员',
};

/** Grade options */
export const GRADE_OPTIONS = [
  '小学一年级', '小学二年级', '小学三年级', '小学四年级', '小学五年级', '小学六年级',
  '初一', '初二', '初三',
  '高一', '高二', '高三',
];

/** Subject options for select dropdowns */
export const SUBJECT_OPTIONS = Object.entries(SUBJECT_LABELS).map(([value, label]) => ({
  value,
  label,
}));
