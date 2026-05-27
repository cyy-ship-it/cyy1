"""AI-powered services for question generation, grading, and tutoring."""

import json
import asyncio
from typing import Optional, List, Dict, Any, AsyncGenerator

from openai import AsyncOpenAI

from app.core.config import settings

# Initialize OpenAI client
client = AsyncOpenAI(
    api_key=settings.LLM_API_KEY,
    base_url=settings.LLM_API_BASE,
)

# Retry configuration
MAX_RETRIES = 3
RETRY_DELAY = 2  # seconds


async def _call_llm(
    system_prompt: str,
    user_prompt: str,
    response_format: Optional[dict] = None,
    temperature: float = 0.7,
    max_tokens: int = 4096,
) -> str:
    """Call the LLM with given prompts and automatic retry on failure."""
    kwargs = {
        "model": settings.LLM_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    if response_format:
        kwargs["response_format"] = response_format

    last_error = None
    for attempt in range(MAX_RETRIES):
        try:
            response = await client.chat.completions.create(**kwargs)
            return response.choices[0].message.content
        except Exception as e:
            last_error = e
            if attempt < MAX_RETRIES - 1:
                wait_time = RETRY_DELAY * (attempt + 1)  # Exponential backoff
                await asyncio.sleep(wait_time)
            else:
                raise last_error

    raise last_error


async def _call_llm_stream(
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.7,
    max_tokens: int = 2048,
) -> AsyncGenerator[str, None]:
    """Call the LLM with streaming response."""
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]

    stream = await client.chat.completions.create(
        model=settings.LLM_MODEL,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
        stream=True,
    )

    async for chunk in stream:
        if chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content


def _parse_json_response(content: str) -> Optional[Any]:
    """Parse JSON from LLM response, handling markdown code blocks."""
    try:
        content = content.strip()
        # Remove markdown code block markers
        if content.startswith("```json"):
            content = content[7:]
        elif content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
        content = content.strip()
        return json.loads(content)
    except json.JSONDecodeError:
        return None


async def generate_questions_ai(
    subject: str,
    grade: str,
    difficulty: str,
    question_type: Optional[str] = None,
    chapter: Optional[str] = None,
    knowledge_points: Optional[List[str]] = None,
    count: int = 5,
    include_explanation: bool = True,
) -> List[Dict[str, Any]]:
    """Generate questions using AI."""
    system_prompt = """你是一位经验丰富的中学教师，擅长出题。请根据要求生成高质量的题目。

题目格式要求（JSON数组）：
[
  {
    "subject": "学科英文名",
    "question_type": "single_choice | multiple_choice | fill_blank | true_false | short_answer",
    "difficulty": "easy | medium | hard",
    "grade": "年级",
    "chapter": "章节名",
    "knowledge_points": ["知识点1", "知识点2"],
    "content": "题目内容（支持Markdown）",
    "options": {"A": "选项A", "B": "选项B", "C": "选项C", "D": "选项D"},  // 选择题必填
    "answer": "正确答案",
    "explanation": "详细解析（包含解题思路、知识点回顾）",
    "hint": "解题提示",
    "score": 1.0
  }
]

要求：
1. 题目内容准确、无歧义
2. 选项要有迷惑性（选择题）
3. 解析要详细，包含解题步骤
4. 难度要适中，符合对应年级水平
5. 知识点标签要准确"""

    user_prompt = f"""请生成 {count} 道题目，要求如下：
- 学科：{subject}
- 年级：{grade}
- 难度：{difficulty}
- 题型：{question_type or '不限'}
- 章节：{chapter or '不限'}
- 知识点：{', '.join(knowledge_points) if knowledge_points else '不限'}
- 包含解析：{'是' if include_explanation else '否'}"""

    content = await _call_llm(system_prompt, user_prompt)

    # Parse JSON response
    questions = _parse_json_response(content)
    if questions is None:
        # Fallback: return a placeholder question
        return [{
            "subject": subject,
            "question_type": question_type or "short_answer",
            "difficulty": difficulty,
            "grade": grade,
            "chapter": chapter or "",
            "knowledge_points": knowledge_points or [],
            "content": f"请解释 {', '.join(knowledge_points) if knowledge_points else '该知识点'} 的核心概念。",
            "answer": "（AI生成失败，请重试）",
            "explanation": "（AI生成失败，请重试）",
            "score": 1.0,
        }]

    if isinstance(questions, dict) and "questions" in questions:
        questions = questions["questions"]
    return questions


async def grade_answer_ai(
    question_content: str,
    correct_answer: str,
    student_answer: str,
    question_type: str,
    max_score: float,
) -> Dict[str, Any]:
    """Grade a student's answer using AI."""
    system_prompt = """你是一位严谨的中学教师，负责批改学生答案。请根据标准答案和题目内容进行批改。

请以JSON格式返回批改结果：
{
  "score": 得分（浮点数，不超过满分），
  "is_correct": true/false,
  "feedback": "详细的批改反馈（指出对错、扣分原因、改进建议）",
  "grading_details": {
    "correct_points": ["答对的部分"],
    "wrong_points": ["答错或遗漏的部分"],
    "suggestion": "学习建议"
  }
}

批改原则：
1. 客观题（选择/判断/填空）：严格按标准答案评分
2. 主观题（简答/论述）：关注核心要点，鼓励部分得分
3. 反馈要具体、有建设性
4. 对于接近正确的答案，可以给部分分数"""

    user_prompt = f"""请批改以下答案：

题目内容：{question_content}
标准答案：{correct_answer}
学生答案：{student_answer}
题型：{question_type}
满分：{max_score}"""

    content = await _call_llm(system_prompt, user_prompt)

    result = _parse_json_response(content)
    if result is None:
        return {
            "score": 0,
            "is_correct": False,
            "feedback": "批改失败，请手动批改。",
            "grading_details": {"suggestion": "请联系教师手动批改。"},
        }
    return result


async def generate_exam_ai(
    title: str,
    subject: str,
    grade: str,
    difficulty: str,
    question_count: int = 10,
    chapters: Optional[List[str]] = None,
    knowledge_points: Optional[List[str]] = None,
    include_explanation: bool = True,
) -> tuple:
    """Generate a complete exam with questions using AI."""
    system_prompt = """你是一位经验丰富的中学教师，负责出试卷。请根据要求生成一套完整的试卷。

请返回JSON格式：
{
  "exam": {
    "title": "试卷标题",
    "description": "试卷说明"
  },
  "questions": [
    {
      "subject": "学科",
      "question_type": "题型",
      "difficulty": "难度",
      "grade": "年级",
      "chapter": "章节",
      "knowledge_points": ["知识点"],
      "content": "题目内容",
      "options": {"A": "...", "B": "..."},
      "answer": "答案",
      "explanation": "解析",
      "score": 分值
    }
  ]
}"""

    user_prompt = f"""请生成一套试卷：
- 标题：{title}
- 学科：{subject}
- 年级：{grade}
- 难度：{difficulty}
- 题目数量：{question_count}
- 章节：{', '.join(chapters) if chapters else '不限'}
- 知识点：{', '.join(knowledge_points) if knowledge_points else '不限'}
- 包含解析：{'是' if include_explanation else '否'}

请确保题型多样化（包含选择题、填空题、简答题等），难度分布合理。"""

    content = await _call_llm(system_prompt, user_prompt)

    try:
        content = content.strip()
        if content.startswith("```json"):
            content = content[7:]
        if content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
        content = content.strip()
        result = json.loads(content)
        return result.get("exam", {"title": title}), result.get("questions", [])
    except json.JSONDecodeError:
        return {"title": title}, []


async def chat_tutor(
    student_question: str,
    subject: Optional[str] = None,
    grade: Optional[str] = None,
    history: Optional[List[Dict]] = None,
) -> str:
    """AI tutor chat - answers student questions with guidance."""
    system_prompt = """你是一位耐心、专业的中学辅导老师。你的教学原则：

1. **引导式教学**：不要直接给答案，而是通过提问引导学生思考
2. **循序渐进**：从基础概念开始，逐步深入
3. **举一反三**：用类比和实例帮助学生理解
4. **鼓励为主**：肯定学生的思考过程，增强学习信心
5. **知识点关联**：将新知识与已学知识建立联系

回复风格：
- 用中文回复
- 适当使用Markdown格式（公式用 $$ 包裹）
- 如果学生问的是题目，先引导思考，再给出解题思路
- 如果学生需要详细讲解，提供完整的知识点讲解"""

    messages = [{"role": "system", "content": system_prompt}]

    if history:
        for msg in history[-10:]:  # Keep last 10 messages for context
            messages.append(msg)

    messages.append({"role": "user", "content": student_question})

    if subject or grade:
        context = f"\n（上下文：学科={subject or '未知'}，年级={grade or '未知'}）"
        messages[-1]["content"] += context

    response = await client.chat.completions.create(
        model=settings.LLM_MODEL,
        messages=messages,
        temperature=0.7,
        max_tokens=2048,
    )

    return response.choices[0].message.content
