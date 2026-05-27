// ===== Enums (must match backend exactly) =====

export enum UserRole {
  STUDENT = 'student',
  TEACHER = 'teacher',
  ADMIN = 'admin',
}

export enum Subject {
  MATH = 'math',
  CHINESE = 'chinese',
  ENGLISH = 'english',
  PHYSICS = 'physics',
  CHEMISTRY = 'chemistry',
  BIOLOGY = 'biology',
  HISTORY = 'history',
  GEOGRAPHY = 'geography',
  POLITICS = 'politics',
}

export enum Difficulty {
  EASY = 'easy',
  MEDIUM = 'medium',
  HARD = 'hard',
  COMPETITION = 'competition',
}

export enum QuestionType {
  SINGLE_CHOICE = 'single_choice',
  MULTIPLE_CHOICE = 'multiple_choice',
  TRUE_FALSE = 'true_false',
  FILL_BLANK = 'fill_blank',
  SHORT_ANSWER = 'short_answer',
  ESSAY = 'essay',
}

export enum ExamType {
  PRACTICE = 'practice',
  QUIZ = 'quiz',
  HOMEWORK = 'homework',
  EXAM = 'exam',
  CUSTOM = 'custom',
}

export enum ExamStatus {
  DRAFT = 'draft',
  PUBLISHED = 'published',
  CLOSED = 'closed',
}

export enum SubmissionStatus {
  PENDING = 'pending',
  GRADED = 'graded',
  REVIEWING = 'reviewing',
}

// ===== API Response Types =====

export interface User {
  id: string;
  username: string;
  email: string;
  nickname?: string;
  role: UserRole;
  grade?: string;
  avatar_url?: string;
  is_active: boolean;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface Question {
  id: string;
  subject: Subject;
  question_type: QuestionType;
  difficulty: Difficulty;
  grade: string;
  chapter?: string;
  knowledge_points?: string[];
  tags?: string[];
  content: string;
  options?: Record<string, string>;
  answer?: string;
  explanation?: string;
  hint?: string;
  score: number;
  is_ai_generated: boolean;
  is_public: boolean;
  usage_count: number;
  correct_rate?: number;
  created_at: string;
}

export interface Exam {
  id: string;
  title: string;
  description?: string;
  exam_type: ExamType;
  status: ExamStatus;
  subject: Subject;
  grade: string;
  difficulty: Difficulty;
  total_score: number;
  time_limit_minutes?: number;
  question_count: number;
  is_ai_generated: boolean;
  created_by?: string;
  created_at: string;
  published_at?: string;
}

export interface ExamDetail extends Exam {
  questions: Question[];
}

export interface Submission {
  id: string;
  student_id: string;
  question_id: string;
  exam_id?: string;
  student_answer: string;
  status: SubmissionStatus;
  score?: number;
  max_score: number;
  is_correct?: boolean;
  feedback?: string;
  grading_details?: Record<string, unknown>;
  submitted_at: string;
  graded_at?: string;
  time_spent_seconds?: number;
}

export interface Notification {
  id: string;
  title: string;
  message: string;
  type: string;
  is_read: boolean;
  created_at: string;
}

export interface KnowledgePointMastery {
  knowledge_point: string;
  total_attempts: number;
  correct_attempts: number;
  correct_rate: number;
  mastery_level: number;
  needs_review: boolean;
}

export interface SubjectAnalytics {
  subject: string;
  total_questions_answered: number;
  correct_count: number;
  correct_rate: number;
  average_score: number;
  total_time_spent_minutes: number;
  knowledge_points: KnowledgePointMastery[];
}

export interface StudentAnalytics {
  student_id: string;
  overall_correct_rate: number;
  total_questions_answered: number;
  total_time_spent_minutes: number;
  streak_days: number;
  subjects: SubjectAnalytics[];
  weak_points: KnowledgePointMastery[];
  strong_points: KnowledgePointMastery[];
}

export interface LearningTrendPoint {
  date: string;
  questions_answered: number;
  correct_rate: number;
  time_spent_minutes: number;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

// ===== Request Types =====

export interface LoginRequest {
  username: string;
  password: string;
}

export interface RegisterRequest {
  username: string;
  email: string;
  password: string;
  nickname?: string;
  grade?: string;
}

export interface QuestionSearchParams {
  subject?: Subject;
  grade?: string;
  difficulty?: Difficulty;
  question_type?: QuestionType;
  chapter?: string;
  knowledge_points?: string[];
  tags?: string[];
  is_public?: boolean;
  is_ai_generated?: boolean;
  page?: number;
  page_size?: number;
}

export interface QuestionGenerateRequest {
  subject: Subject;
  grade: string;
  difficulty: Difficulty;
  question_type?: QuestionType;
  chapter?: string;
  knowledge_points?: string[];
  count: number;
  include_explanation: boolean;
}

export interface ExamCreateRequest {
  title: string;
  description?: string;
  exam_type: ExamType;
  subject: Subject;
  grade: string;
  difficulty: Difficulty;
  total_score: number;
  time_limit_minutes?: number;
  question_ids: string[];
}

export interface ExamSubmitRequest {
  exam_id: string;
  answers: { question_id: string; answer: string }[];
  time_spent_seconds?: number;
}

export interface UserUpdateRequest {
  nickname?: string;
  grade?: string;
  avatar_url?: string;
}

export interface PasswordChangeRequest {
  old_password: string;
  new_password: string;
}
