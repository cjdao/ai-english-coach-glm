# AI English Coach - 设计文档

> 版本：v1.0
> 日期：2026-04-09
> 状态：设计阶段

---

## 目录

- [1. 项目概述](#1-项目概述)
- [2. 核心需求](#2-核心需求)
- [3. 系统架构](#3-系统架构)
- [4. 技术框架选型](#4-技术框架选型)
- [5. 模块详细设计](#5-模块详细设计)
  - [5.1 LLM 抽象层](#51-llm-抽象层)
  - [5.2 教材处理引擎](#52-教材处理引擎)
  - [5.3 Embedding 向量化工具](#53-embedding-向量化工具)
  - [5.4 检索引擎](#54-检索引擎)
  - [5.5 评估器](#55-评估器)
  - [5.6 计划器](#56-计划器)
  - [5.7 授课器](#57-授课器)
  - [5.8 进度追踪器](#58-进度追踪器)
  - [5.9 遗忘曲线复习系统](#59-遗忘曲线复习系统)
  - [5.10 错误追踪与薄弱项分析](#510-错误追踪与薄弱项分析)
  - [5.11 动态调整引擎](#511-动态调整引擎)
- [6. 数据库设计](#6-数据库设计)
- [7. 配置系统](#7-配置系统)
- [8. 项目结构](#8-项目结构)
- [9. 开发阶段与里程碑](#9-开发阶段与里程碑)
- [10. 依赖清单](#10-依赖清单)

---

## 1. 项目概述

AI English Coach 是一个智能英语学习 Agent，基于学习者提供的教材（新概念英语、语法新思维），扮演英语教练的角色，提供从摸底评估、制定计划、授课、练习、复习到动态调整的完整教学闭环。

### 核心定位

- 不是问答机器人，是有计划、有反馈的教学教练
- 以学习者提供的教材为教学蓝本
- 支持接入自定义 LLM 模型（不绑定特定模型提供商）

---

## 2. 核心需求

| 编号 | 需求 | 说明 |
|------|------|------|
| R1 | 教材驱动 | 以新概念英语、语法新思维为教学蓝本 |
| R2 | 摸底评估 | 制定教学计划前评估学习者英语水平 |
| R3 | 教学计划 | 根据评估结果生成个性化教学计划 |
| R4 | 多维教学 | 覆盖词汇、写作、阅读理解、听力 |
| R5 | 进度跟踪 | 跟踪学习进度，记录掌握情况 |
| R6 | 动态调整 | 根据学习进展实时调整教学计划和节奏 |
| R7 | 遗忘曲线 | 基于遗忘曲线安排间隔复习 |
| R8 | 错误追踪 | 记录拼写错误、语法错误，分析错误模式 |
| R9 | 薄弱项强化 | 针对性生成薄弱项训练 |
| R10 | 多模型支持 | 支持 Claude / OpenAI / Ollama / 自定义 API |

---

## 3. 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                          用户界面层                          │
│                  CLI → Web → 小程序 (渐进式)                  │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                      Teaching Agent 层                       │
│                                                             │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌────────────┐  │
│  │ 评估器    │  │ 计划器    │  │ 授课器   │  │ 进度追踪器  │  │
│  │ Assessor │  │ Planner  │  │ Teacher  │  │ Tracker    │  │
│  └──────────┘  └────┬─────┘  └──────────┘  └─────┬──────┘  │
│                     │                            │          │
│  ┌──────────────────▼────────────────────────────▼────────┐ │
│  │               动态调整引擎 (PlanAdjuster)               │ │
│  │  实时分析学习数据 → 调整计划 → 生成薄弱项训练             │ │
│  └────────────────────────┬───────────────────────────────┘ │
│                           │                                 │
│  ┌────────────────────────▼───────────────────────────────┐ │
│  │              遗忘曲线系统 (ReviewScheduler)              │ │
│  │  SM-2 算法 → 每日复习队列 → 间隔动态调整                 │ │
│  └────────────────────────────────────────────────────────┘ │
│                                                             │
│  ┌────────────────────────────────────────────────────────┐ │
│  │              错误分析器 (ErrorAnalyzer)                  │ │
│  │  错误分类 → 模式识别 → 薄弱项标记 → 训练建议生成         │ │
│  └────────────────────────────────────────────────────────┘ │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                          引擎层                              │
│                                                             │
│  ┌────────────────────┐  ┌────────────────────┐             │
│  │  教材处理引擎       │  │  LLM 抽象层         │             │
│  │  PDF→结构化→向量化  │  │  多模型适配          │             │
│  └────────────────────┘  └────────────────────┘             │
│  ┌────────────────────┐  ┌────────────────────┐             │
│  │  检索引擎           │  │  Prompt 模板管理    │             │
│  │  FAISS + 元数据过滤  │  │                     │             │
│  └────────────────────┘  └────────────────────┘             │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                          数据层                              │
│                                                             │
│  ┌────────────┐  ┌────────────┐  ┌────────────────────────┐ │
│  │  教材库     │  │  向量索引   │  │  SQLite 数据库          │ │
│  │  结构化JSON │  │  FAISS文件  │  │  ├ learner_profiles    │ │
│  │            │  │  (可拷贝)   │  │  ├ review_items        │ │
│  │            │  │            │  │  ├ error_records        │ │
│  │            │  │            │  │  ├ sessions             │ │
│  │            │  │            │  │  ├ teaching_plans       │ │
│  │            │  │            │  │  └ mastery_map          │ │
│  └────────────┘  └────────────┘  └────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

---

## 4. 技术框架选型

### 4.1 总览

| 模块 | 技术选型 | 说明 |
|------|---------|------|
| 开发语言 | Python | 生态最成熟，OCR/向量库/LLM 工具链完整 |
| LLM 接入 | 抽象层 + 多 Provider | 支持 Claude / OpenAI / Ollama / 自定义 OpenAI 兼容 API |
| PDF 文字提取 | PyMuPDF | 文字版 PDF 直接提取，零成本 100% 准确 |
| OCR | RapidOCR (ONNX) | 基于 PaddleOCR 模型，ONNXRuntime 推理，轻量跨平台 |
| 文本结构化 | LLM 辅助 | 调用 LLM 将原始文本整理成结构化 JSON |
| Embedding（构建） | BGE-M3 | 服务器端运行，中英双语最佳 |
| Embedding（查询） | API 调用 | 不占本地资源，向量空间与构建时一致 |
| 向量存储 | FAISS | 纯文件，可拷贝，毫秒级检索 |
| 关系数据 | SQLite | 轻量嵌入式，单文件，无需额外服务 |
| 配置格式 | YAML | 人类可读，支持注释 |
| 用户界面 | CLI 先行 | 后期扩展 Web / 小程序 |

### 4.2 LLM 选型策略

不绑定死 LLM，通过抽象层支持多模型接入：

| 场景 | 推荐模型 | 原因 |
|------|---------|------|
| 日常教学对话 | Ollama 本地模型（qwen3 等） | 零成本，响应快 |
| 复杂评估 / 长文本结构化 | Claude / GPT-4 | 指令遵循强 |
| 教材文本结构化 | 任意可用模型 | 一次性任务 |

### 4.3 Embedding 选型策略

构建和查询分离：

| 阶段 | 方案 | 理由 |
|------|------|------|
| 构建（服务器，一次性） | BGE-M3 本地运行 | 质量最高，中英双语，服务器有资源 |
| 查询（运行时，每次） | 同模型的 API 服务 | 不占本地资源，向量空间一致 |

备选方案（降级）：

| 档位 | 模型 | 磁盘 | 内存 | 质量 |
|------|------|------|------|------|
| 轻量 | bge-small-zh-v1.5 | ~130MB | ~500MB | ★★★ |
| 标准 | bge-large-zh-v1.5 | ~1.3GB | ~2GB | ★★★★ |
| 重型 | BGE-M3 | ~2.2GB | ~4GB | ★★★★★ |

---

## 5. 模块详细设计

### 5.1 LLM 抽象层

**职责**：屏蔽不同 LLM 提供商的差异，为上层提供统一接口。

**接口定义**：

```python
from abc import ABC, abstractmethod
from dataclasses import dataclass

@dataclass
class LLMResponse:
    content: str
    model: str
    tokens_used: int

class LLMProvider(ABC):
    @abstractmethod
    def chat(self, messages: list[dict], **kwargs) -> LLMResponse:
        """多轮对话"""
        pass

    @abstractmethod
    def generate(self, prompt: str, system: str = "", **kwargs) -> LLMResponse:
        """单次生成"""
        pass

    @abstractmethod
    def get_context_limit(self) -> int:
        """返回模型上下文窗口大小"""
        pass
```

**Provider 实现**：

| Provider | 实现类 | 说明 |
|----------|--------|------|
| Claude | `ClaudeProvider` | 使用 anthropic SDK |
| OpenAI | `OpenAIProvider` | 使用 openai SDK |
| Ollama | `OllamaProvider` | 调用本地 Ollama API |
| 自定义 | `OpenAICompatibleProvider` | 任何 OpenAI 兼容 API |

**模型路由（可选）**：

```python
class ModelRouter:
    """根据任务复杂度自动选择模型"""

    def select_model(self, task_type: str, content_length: int) -> LLMProvider:
        if task_type == "assessment" or content_length > 50000:
            return self.big_model      # 复杂评估用强模型
        elif task_type == "daily_chat":
            return self.small_model    # 日常对话用轻量模型
        else:
            return self.default_model
```

---

### 5.2 教材处理引擎

**职责**：将 PDF 教材转化为结构化 JSON 数据。

#### 5.2.1 处理管线

```
PDF 输入（扫描版/文字版）
        │
        ▼
  ┌─ 逐页检测 ─┐
  │             │
文字版        扫描版
  │             │
  ▼             ▼
PyMuPDF      页面转图片 → RapidOCR
直接提取       (ONNX 推理)
  │             │
  └──────┬──────┘
         ▼
  原始文本（两条路径汇合）
         │
         ▼
  LLM 结构化对齐
  - 修正 OCR 错误
  - 分离课文/词汇/语法/练习
  - 输出标准 JSON
         │
         ▼
  结构化 JSON 文件
  （每课一个文件）
```

#### 5.2.2 文字版 vs 扫描版检测

```python
TEXT_THRESHOLD = 50  # 每页文字少于 50 字符视为扫描页

def detect_page_type(page):
    text = page.get_text().strip()
    return "text" if len(text) >= TEXT_THRESHOLD else "scanned"
```

#### 5.2.3 文字版提取

使用 PyMuPDF 的 `get_text()` 直接提取，同时保留 block 级别的位置信息用于版面分析。

#### 5.2.4 扫描版 OCR

```python
from rapidocr_onnxruntime import RapidOCR

ocr = RapidOCR()  # 默认支持中英文

def ocr_page(image_array):
    result, _ = ocr(image_array)
    # result: [[bbox, text, confidence], ...]
    return result
```

#### 5.2.5 输出数据结构

```json
{
  "book": "新概念英语第二册",
  "lesson_number": 12,
  "title": "Goodbye and good luck",
  "text": "Our neighbour, Captain Charles Alison, will sail from Portsmouth tomorrow...",
  "vocabulary": [
    {
      "word": "luck",
      "phonetic": "/lʌk/",
      "definition": "运气",
      "example": "Good luck!"
    }
  ],
  "grammar_points": [
    "将来进行时: will be doing",
    "感叹句结构"
  ],
  "exercises": [
    {
      "type": "comprehension",
      "question": "What will Captain Alison do?",
      "answer": "He will sail from Portsmouth."
    },
    {
      "type": "vocabulary",
      "question": "Give the opposite of 'good luck'.",
      "answer": "bad luck"
    }
  ]
}
```

#### 5.2.6 LLM 结构化 Prompt

```
以下是从教材中提取的原始文本，可能包含 OCR 错误或格式混乱。

请整理成以下 JSON 格式：
{
  "lesson_number": 课号,
  "title": "课文标题",
  "text": "课文正文完整内容",
  "vocabulary": [{"word": "英文单词", "phonetic": "音标", "definition": "中文释义"}],
  "grammar_points": ["语法点1", "语法点2"],
  "exercises": [{"type": "类型", "content": "题目内容", "answer": "答案"}]
}

要求：
1. 修正明显的 OCR 错误
2. 严格分离课文正文和词汇表
3. 练习题保留完整题干
4. 只输出 JSON
```

---

### 5.3 Embedding 向量化工具

**职责**：将结构化教材 JSON 向量化，构建 FAISS 索引。独立可执行程序，在服务器上运行。

#### 5.3.1 独立工具设计

```
embed_tool/                    # 独立部署到服务器
├── main.py                    # CLI 入口
├── chunker.py                 # 文本切分
├── embedder.py                # Embedding 逻辑
├── indexer.py                 # FAISS 索引构建
├── config.yaml                # 服务器配置（BGE-M3）
└── requirements.txt           # 独立依赖
```

#### 5.3.2 文本切分策略

| 内容类型 | 切分粒度 | 说明 |
|----------|---------|------|
| 课文正文 | 按段落 | 每段一个 chunk |
| 词汇 | 每个词 + 释义 + 例句 | 一个 chunk |
| 语法点 | 每个语法点 | 一个 chunk |
| 练习题 | 每道题 | 一个 chunk |

每个 chunk 携带元数据：

```json
{
  "content": "Our neighbour, Captain Charles Alison, will sail from Portsmouth tomorrow...",
  "type": "text",
  "book": "新概念英语第二册",
  "lesson": 12,
  "paragraph_index": 0
}
```

#### 5.3.3 使用流程

```bash
# 在服务器上运行（一次性）
python embed_tool/main.py \
  --input data/textbooks/ \
  --output data/index/ \
  --model BAAI/bge-m3

# 输出文件（拷贝回本地即可使用）
# data/index/textbook.index       ← FAISS 索引
# data/index/textbook.meta.json   ← 元数据
```

#### 5.3.4 运行时 vs 构建时分离

| 阶段 | 环境 | 模型 | 说明 |
|------|------|------|------|
| 构建 | 服务器 | BGE-M3 本地 | 一次性，质量优先 |
| 查询 | 本地应用 | 同模型 API 服务 | 不占本地资源 |

> **重要**：构建和查询必须使用同一 Embedding 模型，否则向量空间不兼容。

---

### 5.4 检索引擎

**职责**：加载预构建的 FAISS 索引，执行相似度检索，支持元数据过滤。

#### 5.4.1 检索接口

```python
class TextbookSearcher:
    def search(self, query: str, top_k: int = 5, filters: dict = None) -> list[dict]:
        """
        query:  自然语言查询
        top_k:  返回结果数
        filters: 元数据过滤条件，如 {"type": "grammar", "book": "新概念英语第二册"}
        """
        pass
```

#### 5.4.2 使用场景

| 场景 | 检索方式 | 说明 |
|------|---------|------|
| 当前课教学 | 不用检索 | 直接读 JSON 文件 |
| 跨课语法查询 | RAG 检索 | "哪些课用到了现在完成时？" |
| 词汇多语境检索 | RAG 检索 | 找该词在所有课文中的用法 |
| 薄弱项训练素材 | RAG 检索 | 找包含该语法点的课文 |
| 课后练习生成 | 不用检索 | 基于当前课 JSON 生成 |

规律：**课内操作直接读 JSON，跨课检索用向量库**。

---

### 5.5 评估器

**职责**：评估学习者英语水平，为教学计划提供数据基础。

#### 5.5.1 评估维度

| 维度 | 评估方式 | 题量 |
|------|---------|------|
| 词汇量 | 选择题、拼写题 | 30 题 |
| 语法 | 改错题、填空题 | 20 题 |
| 阅读理解 | 短文阅读 + 理解题 | 3 篇 × 5 题 |
| 写作 | 看图写话 / 命题写作 | 1 题 |
| 听力 | 听录音选择（后期支持） | 10 题 |

#### 5.5.2 水平分级

| 等级 | 对应教材 | CEFR 对应 |
|------|---------|-----------|
| beginner | 新概念英语第一册 | A1 |
| elementary | 新概念英语第一册后半 ~ 第二册前半 | A2 |
| intermediate | 新概念英语第二册后半 ~ 第三册 | B1 |
| upper_intermediate | 新概念英语第三册后半 ~ 第四册 | B2 |
| advanced | 新概念英语第四册 | C1 |

---

### 5.6 计划器

**职责**：根据评估结果和教材目录生成个性化教学计划。

#### 5.6.1 计划数据结构

```json
{
  "learner_id": "user_001",
  "created_at": "2026-04-09",
  "current_level": "elementary",
  "target_level": "intermediate",
  "start_book": "新概念英语第二册",
  "start_lesson": 25,
  "daily_study_minutes": 30,
  "schedule": [
    {
      "day": 1,
      "date": "2026-04-10",
      "sessions": [
        {"type": "review", "duration_min": 10, "items": "遗忘曲线复习队列"},
        {"type": "new_lesson", "lesson": 25, "duration_min": 20}
      ]
    }
  ],
  "estimated_completion": "2026-07-10"
}
```

---

### 5.7 授课器

**职责**：执行单课教学，包括课文讲解、词汇教学、语法教学、练习。

#### 5.7.1 授课流程

```
[展示课文标题] → [课文朗读/展示] → [词汇讲解] → [语法讲解] → [练习] → [批改反馈]
```

#### 5.7.2 教学维度覆盖

| 维度 | 教学方式 | 练习形式 |
|------|---------|---------|
| 词汇 | 讲解词义、音标、例句 | 拼写、选择、造句 |
| 语法 | 规则讲解 + 课文中的实例 | 填空、改错、翻译 |
| 阅读理解 | 课文精读 + 问题引导 | 理解题、段落大意 |
| 写作 | 仿写、改写课文 | 写作练习 + LLM 批改 |
| 听力 | 课文听力（后期支持） | 听写、听选 |

---

### 5.8 进度追踪器

**职责**：记录每次学习 session 的数据，维护学习者画像。

#### 5.8.1 学习者画像

```python
@dataclass
class LearnerProfile:
    learner_id: str

    # 基础信息
    level: str                       # 当前水平
    target_level: str                # 目标水平
    daily_study_minutes: int         # 每天可用时间

    # 能力雷达（0-100 动态评分）
    vocabulary_score: float
    grammar_score: float
    reading_score: float
    writing_score: float
    listening_score: float

    # 薄弱项
    weak_grammar_points: list[str]
    weak_vocabulary: list[str]
    error_patterns: list[dict]

    # 学习统计
    total_study_days: int
    total_minutes: int
    current_streak: int
    lessons_completed: list[str]

    # 掌握矩阵：知识点 → 掌握程度 (0.0 ~ 1.0)
    mastery_map: dict[str, float]
```

#### 5.8.2 Session 记录

每次学习 session 记录：

```json
{
  "session_id": "sess_20260410_001",
  "learner_id": "user_001",
  "date": "2026-04-10",
  "lesson_id": "nce2_12",
  "session_type": "new_lesson",
  "accuracy": 0.78,
  "duration_minutes": 25,
  "errors": [
    {
      "type": "spelling",
      "expected": "neighbour",
      "actual": "neighbor",
      "context": "Our n___ is Captain Alison."
    }
  ]
}
```

---

### 5.9 遗忘曲线复习系统

**职责**：基于改进的 SM-2 算法，调度每日复习内容。

#### 5.9.1 复习对象

不只是单词，还包括：

| 复习类型 | 内容 | 间隔起点 |
|----------|------|---------|
| vocabulary | 单词拼写、释义 | 首次学完该词 |
| grammar | 语法规则应用 | 首次学完该语法点 |
| sentence_pattern | 句型结构 | 首次学完该句型 |
| reading_comprehension | 课文理解要点 | 首次学完该课 |

#### 5.9.2 SM-2 改进算法

```
首次学习
   │
   ▼
间隔序列（动态调整）：
   20分钟 → 1天 → 2天 → 4天 → 7天 → 15天 → 30天 → ...

每次复习评估回忆质量（0-5）：

   评分 0-2：回退到最短间隔，重新学习
   评分 3：  间隔不变，再次复习
   评分 4：  间隔 × 当前难度因子
   评分 5：  间隔 × 难度因子 × 1.3（奖励加速）
```

#### 5.9.3 ReviewItem 数据结构

```python
@dataclass
class ReviewItem:
    id: str
    learner_id: str
    item_type: str              # vocabulary / grammar / sentence_pattern / reading

    content: str                # 复习内容
    related_lesson: str         # 关联课文

    # SM-2 核心参数
    easiness_factor: float = 2.5    # 难度因子（≥1.3）
    interval: int = 0               # 当前间隔（天）
    repetitions: int = 0            # 连续正确次数

    # 时间
    last_review: datetime = None
    next_review: datetime = None

    # 关联错误记录
    error_count: int = 0
```

#### 5.9.4 每日复习队列生成

```python
def get_daily_review(learner_id, date) -> ReviewSession:
    due_items = 查询所有 next_review <= date 的项目

    排序优先级：
      1. 逾期天数多的优先
      2. 错误率高的优先

    控制每日复习量：
      - 新学项目：每天 ≤ 10 个
      - 复习项目：每天 ≤ 30 个

    return ReviewSession(new_items=..., review_items=...)
```

---

### 5.10 错误追踪与薄弱项分析

**职责**：记录每次错误，分析错误模式，标记薄弱项，生成针对性训练建议。

#### 5.10.1 错误分类体系

| 一级分类 | 二级分类 | 示例 |
|----------|---------|------|
| spelling | letter_swap | "neighbour" → "neighbrou" |
| spelling | letter_missing | "captain" → "captin" |
| spelling | homophone | "their" → "there" |
| grammar | tense | "I go" → "I went" (应为过去时) |
| grammar | article | "I am student" → 缺少 "a" |
| grammar | preposition | "depend of" → "depend on" |
| grammar | word_order | "I very like it" → "I like it very much" |
| grammar | subject_verb_agreement | "He go" → "He goes" |
| vocabulary | wrong_word | "big" 用在应该用 "large" 的语境 |
| vocabulary | wrong_form | "happiness" → "happy" (词性错误) |
| vocabulary | collocation | "do a mistake" → "make a mistake" |
| comprehension | misunderstanding | 阅读理解选错 |
| writing | coherence | 写作逻辑不连贯 |

#### 5.10.2 ErrorRecord 数据结构

```python
@dataclass
class ErrorRecord:
    id: str
    learner_id: str

    error_type: str             # spelling / grammar / vocabulary / comprehension / writing
    sub_type: str               # 二级分类

    expected: str               # 正确答案
    actual: str                 # 学习者的答案
    context: str                # 出错时的上下文

    related_lesson: str         # 关联课文
    related_knowledge: str      # 关联知识点

    timestamp: datetime
    session_id: str
```

#### 5.10.3 错误模式分析

```python
class ErrorAnalyzer:
    def analyze_patterns(self, learner_id, window_days=14) -> ErrorPatternReport:
        recent_errors = 获取最近 window_days 的错误记录

        patterns = []

        # 1. 高频错误语法点
        grammar_freq = Counter(e.sub_type for e in grammar_errors)
        top_3 = grammar_freq.most_common(3)

        # 2. 反复拼错的词（出现 ≥ 2 次）
        spelling_freq = Counter(e.expected for e in spelling_errors)
        persistently_wrong = [w for w, c in spelling_freq.items() if c >= 2]

        # 3. 系统性错误（母语干扰）
        systemic_errors = [e for e in errors if e.sub_type in ("article", "preposition")]
        if len(systemic_errors) > 5:
            → 标记为母语干扰型薄弱项

        return ErrorPatternReport(patterns=patterns)
```

#### 5.10.4 针对性训练生成

根据薄弱项生成专项练习：

```python
class WeakPointTrainer:
    def generate_training(self, learner: LearnerProfile) -> TrainingSession:
        for weak_grammar in learner.weak_grammar_points:
            # 从教材中检索用到该语法点的课文
            related_texts = searcher.search(weak_grammar, filters={"type": "grammar"})

            # 用 LLM 生成针对性练习
            prompt = f"""
            学习者在 [{weak_grammar}] 反复出错。
            基于以下课文素材生成 5 道针对性练习：
            {related_texts}

            练习类型混合：
            - 2 道填空题
            - 2 道改错题
            - 1 道翻译题
            """
```

---

### 5.11 动态调整引擎

**职责**：综合复习数据、错误分析、进度数据，动态调整教学计划。

#### 5.11.1 调整决策树

```
每次 session 结束后触发：

  ┌─ 正确率分析 ──────────────────────┐
  │                                    │
  ▼                                    ▼
正确率 ≥ 85%                     正确率 < 60%
掌握良好                          掌握不足
  │                                    │
  ▼                                    ▼
加速进度                           诊断原因
- 可跳过部分练习                   - 分析错误类型
- 推进新课                         - 生成针对性训练
                                   - 不安排新内容
```

#### 5.11.2 触发条件

| 触发条件 | 动作 |
|----------|------|
| 同一知识点连续 3 次错误 | 插入该知识点的专项训练 |
| 整体正确率连续 2 次下降 | 回退复习前 2 课 |
| 词汇掌握率 < 70% | 暂停新课，词汇巩固 |
| 连续 5 天未学习 | 降低每日新内容量 |
| 待复习项 > 20 | 以复习为主，减少新课 |
| 连续正确率 > 90% 持续 3 天 | 可加速进度 |

#### 5.11.3 Session 类型决策

```python
def determine_session_type(accuracy, trend, overdue_count):
    if overdue_count > 20:
        return "review_only"        # 纯复习日
    elif accuracy < 0.60:
        return "remedial"           # 补救教学
    elif accuracy >= 0.85:
        return "new_lesson"         # 新课
    else:
        return "mixed_review_new"   # 复习 + 少量新内容
```

---

## 6. 数据库设计

### 6.1 ER 图

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│learners      │     │plans         │     │sessions      │
├──────────────┤     ├──────────────┤     ├──────────────┤
│id (PK)       │──┐  │id (PK)       │     │id (PK)       │
│name          │  │  │learner_id(FK)│     │learner_id(FK)│
│level         │  │  │level         │     │plan_id (FK)  │
│target_level  │  │  │schedule_json │     │lesson_id     │
│daily_minutes │  │  │created_at    │     │type          │
│created_at    │  │  │updated_at    │     │accuracy      │
└──────────────┘  │  └──────────────┘     │duration_min  │
                  │                       │created_at    │
                  │                       └──────┬───────┘
                  │                              │
                  │  ┌──────────────┐     ┌──────▼───────┐
                  │  │review_items  │     │error_records │
                  │  ├──────────────┤     ├──────────────┤
                  │  │id (PK)       │     │id (PK)       │
                  └─►│learner_id(FK)│     │learner_id(FK)│
                     │item_type     │     │session_id(FK)│
                     │content       │     │error_type    │
                     │e_factor      │     │sub_type      │
                     │interval      │     │expected      │
                     │repetitions   │     │actual        │
                     │last_review   │     │context       │
                     │next_review   │     │related_lesson│
                     └──────────────┘     │timestamp     │
                                          └──────────────┘
                  ┌──────────────┐
                  │mastery_map   │
                  ├──────────────┤
                  │id (PK)       │
                  │learner_id(FK)│
                  │knowledge_pt  │
                  │mastery_level │  (0.0 ~ 1.0)
                  │updated_at    │
                  └──────────────┘
```

### 6.2 建表语句

```sql
-- 学习者
CREATE TABLE learners (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    level TEXT DEFAULT 'beginner',
    target_level TEXT DEFAULT 'intermediate',
    daily_study_minutes INTEGER DEFAULT 30,
    vocabulary_score REAL DEFAULT 0,
    grammar_score REAL DEFAULT 0,
    reading_score REAL DEFAULT 0,
    writing_score REAL DEFAULT 0,
    listening_score REAL DEFAULT 0,
    total_study_days INTEGER DEFAULT 0,
    total_minutes INTEGER DEFAULT 0,
    current_streak INTEGER DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 教学计划
CREATE TABLE plans (
    id TEXT PRIMARY KEY,
    learner_id TEXT NOT NULL REFERENCES learners(id),
    current_level TEXT,
    target_level TEXT,
    start_book TEXT,
    start_lesson INTEGER,
    daily_study_minutes INTEGER,
    schedule_json TEXT,
    estimated_completion DATE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 学习 session
CREATE TABLE sessions (
    id TEXT PRIMARY KEY,
    learner_id TEXT NOT NULL REFERENCES learners(id),
    plan_id TEXT REFERENCES plans(id),
    date DATE NOT NULL,
    lesson_id TEXT,
    session_type TEXT CHECK(session_type IN ('new_lesson','review','remedial','mixed_review_new','review_only','assessment')),
    accuracy REAL,
    duration_minutes INTEGER,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 复习项目
CREATE TABLE review_items (
    id TEXT PRIMARY KEY,
    learner_id TEXT NOT NULL REFERENCES learners(id),
    item_type TEXT CHECK(item_type IN ('vocabulary','grammar','sentence_pattern','reading')),
    content TEXT NOT NULL,
    related_lesson TEXT,
    easiness_factor REAL DEFAULT 2.5,
    interval_days INTEGER DEFAULT 0,
    repetitions INTEGER DEFAULT 0,
    error_count INTEGER DEFAULT 0,
    last_review DATE,
    next_review DATE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 错误记录
CREATE TABLE error_records (
    id TEXT PRIMARY KEY,
    learner_id TEXT NOT NULL REFERENCES learners(id),
    session_id TEXT REFERENCES sessions(id),
    error_type TEXT NOT NULL,
    sub_type TEXT,
    expected TEXT,
    actual TEXT,
    context TEXT,
    related_lesson TEXT,
    related_knowledge TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 掌握矩阵
CREATE TABLE mastery_map (
    id TEXT PRIMARY KEY,
    learner_id TEXT NOT NULL REFERENCES learners(id),
    knowledge_point TEXT NOT NULL,
    mastery_level REAL DEFAULT 0.0,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(learner_id, knowledge_point)
);

-- 索引
CREATE INDEX idx_review_next ON review_items(learner_id, next_review);
CREATE INDEX idx_errors_learner ON error_records(learner_id, error_type);
CREATE INDEX idx_sessions_date ON sessions(learner_id, date);
CREATE INDEX idx_mastery_learner ON mastery_map(learner_id);
```

---

## 7. 配置系统

### 7.1 主配置文件

```yaml
# config.yaml

app:
  name: "AI English Coach"
  data_dir: "./data"
  database: "./data/coach.db"

llm:
  # 默认使用的模型
  provider: "ollama"
  model: "qwen3:8b"
  base_url: "http://localhost:11434"
  api_key: ""
  context_limit: 32000

  # 备用模型（复杂任务自动切换）
  # fallback:
  #   provider: "claude"
  #   model: "claude-sonnet-4-20250514"
  #   api_key: "sk-xxx"
  #   context_limit: 200000

embedding:
  # 构建时配置（服务器上用）
  build:
    provider: "bge_m3"
    model_name: "BAAI/bge-m3"
    dimension: 1024
    batch_size: 32

  # 查询时配置（本地应用用）
  query:
    provider: "openai"                    # 或 "remote" 调服务器
    model_name: "text-embedding-3-small"
    api_key: ""
    base_url: ""
    dimension: 1536

textbook:
  source_dir: "./data/textbooks"
  index_dir: "./data/index"
  supported_books:
    - name: "新概念英语"
      levels: ["第一册", "第二册", "第三册", "第四册"]
    - name: "语法新思维"

review:
  max_new_per_day: 10
  max_review_per_day: 30
  min_easiness_factor: 1.3

teaching:
  mastery_threshold: 0.85        # 掌握程度阈值
  weak_point_error_threshold: 3  # 连续错误次数标记为薄弱项
```

---

## 8. 项目结构

```
ai-english-coach/
│
├── config.yaml                    # 主配置文件
├── requirements.txt               # Python 依赖
├── DESIGN.md                      # 本设计文档
│
├── main.py                        # 应用入口
│
├── src/
│   ├── __init__.py
│   │
│   ├── config.py                  # 配置加载
│   │
│   ├── llm/                       # LLM 抽象层
│   │   ├── __init__.py
│   │   ├── base.py                # LLMProvider 抽象接口
│   │   ├── providers/
│   │   │   ├── __init__.py
│   │   │   ├── claude.py          # Claude 实现
│   │   │   ├── openai.py          # OpenAI 实现
│   │   │   ├── ollama.py          # Ollama 实现
│   │   │   └── custom.py          # 自定义 OpenAI 兼容 API
│   │   └── router.py              # 模型路由（可选）
│   │
│   ├── textbook/                  # 教材处理（Phase 1）
│   │   ├── __init__.py
│   │   ├── parser.py              # PDF 解析调度
│   │   ├── text_extractor.py      # PyMuPDF 文字提取
│   │   ├── ocr_extractor.py       # RapidOCR 扫描识别
│   │   ├── cleaner.py             # 文本清洗
│   │   ├── structurer.py          # LLM 结构化
│   │   ├── splitter.py            # 课文边界切分
│   │   └── models.py              # Lesson 等数据结构
│   │
│   ├── embedding/                 # Embedding 抽象层（运行时查询用）
│   │   ├── __init__.py
│   │   ├── base.py                # EmbeddingProvider 接口
│   │   ├── bge_m3.py              # BGE-M3 本地
│   │   ├── openai_emb.py          # OpenAI / 兼容 API
│   │   └── ollama_emb.py          # Ollama
│   │
│   ├── retrieval/                 # 检索引擎
│   │   ├── __init__.py
│   │   ├── vector_store.py        # FAISS 向量存储
│   │   └── searcher.py            # 检索入口
│   │
│   ├── assessment/                # 评估器（Phase 3）
│   │   ├── __init__.py
│   │   ├── assessor.py            # 评估逻辑
│   │   └── question_bank.py       # 评估题库
│   │
│   ├── planning/                  # 计划器（Phase 3）
│   │   ├── __init__.py
│   │   ├── planner.py             # 计划生成
│   │   └── models.py              # Plan 数据结构
│   │
│   ├── teaching/                  # 授课器（Phase 2）
│   │   ├── __init__.py
│   │   ├── teacher.py             # 授课核心
│   │   ├── exercise_gen.py        # 练习生成
│   │   └── prompt_templates.py    # Prompt 模板
│   │
│   ├── tracking/                  # 进度追踪（Phase 4）
│   │   ├── __init__.py
│   │   ├── tracker.py             # 进度追踪核心
│   │   └── learner_profile.py     # 学习者画像
│   │
│   ├── review/                    # 遗忘曲线复习（Phase 5）
│   │   ├── __init__.py
│   │   ├── scheduler.py           # SM-2 调度算法
│   │   ├── session.py             # 复习 session 管理
│   │   └── models.py              # ReviewItem 数据结构
│   │
│   ├── error_tracking/            # 错误追踪（Phase 6）
│   │   ├── __init__.py
│   │   ├── recorder.py            # 错误记录
│   │   ├── analyzer.py            # 模式分析
│   │   ├── weak_point_trainer.py  # 薄弱项训练生成
│   │   └── models.py              # ErrorRecord 数据结构
│   │
│   ├── adjustment/                # 动态调整（Phase 7）
│   │   ├── __init__.py
│   │   ├── plan_adjuster.py       # 调整决策引擎
│   │   └── rules.py               # 调整规则配置
│   │
│   └── storage/                   # 数据存储
│       ├── __init__.py
│       └── database.py            # SQLite 操作封装
│
├── embed_tool/                    # 独立向量化工具（部署到服务器）
│   ├── main.py                    # CLI 入口
│   ├── chunker.py                 # 文本切分
│   ├── embedder.py                # Embedding 逻辑
│   ├── indexer.py                 # FAISS 索引构建
│   ├── config.yaml                # 服务器配置
│   └── requirements.txt           # 独立依赖
│
├── data/
│   ├── textbooks/                 # 结构化教材 JSON（Phase 1 产出）
│   │   └── new_concept_en/
│   │       ├── book1/
│   │       │   ├── lesson_01.json
│   │       │   └── ...
│   │       └── book2/
│   │
│   ├── index/                     # FAISS 索引（embed_tool 产出，可拷贝）
│   │   ├── textbook.index
│   │   └── textbook.meta.json
│   │
│   └── coach.db                   # SQLite 数据库
│
├── tests/                         # 测试
│   ├── test_llm.py
│   ├── test_textbook.py
│   ├── test_embedding.py
│   ├── test_review.py
│   └── test_error_analyzer.py
│
└── prompts/                       # Prompt 模板文件
    ├── teach_lesson.md
    ├── assess_level.md
    ├── generate_plan.md
    ├── generate_exercise.md
    └── structure_text.md
```

---

## 9. 开发阶段与里程碑

### 核心原则

```
每个 Phase 必须满足：
  1. 能独立运行和测试（不是半成品）
  2. 交付物用户能实际体验
  3. 为下一阶段留下清晰接口，但不提前实现
```

### Phase 0 — 地基

| 项目 | 说明 |
|------|------|
| 目标 | 项目骨架 + 配置系统 + LLM 抽象层（只实现一个 provider） |
| 交付物 | `python main.py` → 发一句话给 LLM → 打印回复 |
| 新增文件 | `main.py`, `src/config.py`, `src/llm/base.py`, `src/llm/providers/ollama.py`, `config.yaml` |
| 验证标准 | 能调通一个 LLM，打印返回结果 |
| 依赖 | PyMuPDF |

### Phase 1 — 教材结构化

| 项目 | 说明 |
|------|------|
| 目标 | PDF → 结构化 JSON，和教学逻辑完全解耦 |
| 交付物 | 命令行工具，输入 PDF，输出结构化课程 JSON |
| 新增文件 | `src/textbook/` 下所有文件 |
| 验证标准 | `python -m textbook.parser input.pdf --output data/textbooks/` 输出完整 JSON |
| 依赖 | rapidocr-onnxruntime, numpy |
| 风险 | OCR 质量 — 教材数据质量决定系统上限 |

### Phase 1.5 — 向量化 & RAG 检索引擎

| 项目 | 说明 |
|------|------|
| 目标 | 结构化教材 JSON → FAISS 索引，支持相似度检索 |
| 交付物 | 独立的 `embed_tool/`，可在服务器运行；本地 `TextbookSearcher` 可检索 |
| 新增文件 | `embed_tool/`, `src/embedding/`, `src/retrieval/` |
| 验证标准 | `python embed_tool/main.py` 构建索引；检索 "现在完成时" 返回相关课文 |
| 依赖 | FlagEmbedding, faiss-cpu |
| 说明 | 构建在服务器跑（BGE-M3），查询在本地跑（API） |

### Phase 2 — 单课教学

| 项目 | 说明 |
|------|------|
| 目标 | 能教一课书（最小可用产品） |
| 交付物 | CLI 选课 → Agent 讲授 → 练习 → 批改 |
| 新增文件 | `src/teaching/` |
| 验证标准 | 作为学习者跟 Agent 学一课，体验完整教学流程 |
| 说明 | 不做计划、不做评估、不做跟踪。验证 "LLM 能不能当好英语老师" |

### Phase 3 — 评估 + 计划

| 项目 | 说明 |
|------|------|
| 目标 | 摸底评估 → 生成个性化教学计划 |
| 交付物 | 评估测试 → 水平判定 → N 周教学计划存入数据库 |
| 新增文件 | `src/assessment/`, `src/planning/`, `src/storage/` |
| 验证标准 | 评估能区分不同水平；计划包含具体到"哪天学哪课" |
| 说明 | 此阶段引入 SQLite |

### Phase 4 — 进度跟踪 + 计划执行

| 项目 | 说明 |
|------|------|
| 目标 | 按计划推进，记录学了什么 |
| 交付物 | 每天打开显示计划进度，学完更新，连续使用进度连贯 |
| 新增文件 | `src/tracking/` |
| 验证标准 | 连续使用 3 天，进度数据正确 |

### Phase 5 — 遗忘曲线复习

| 项目 | 说明 |
|------|------|
| 目标 | SM-2 间隔复习，每天自动安排复习内容 |
| 交付物 | 复习队列自动生成，答对间隔拉长，答错间隔缩短 |
| 新增文件 | `src/review/` |
| 验证标准 | 可模拟时间流逝测试调度逻辑 |
| 说明 | 纯算法模块，不依赖 LLM，可用单元测试充分验证 |

### Phase 6 — 错误追踪 + 薄弱项分析

| 项目 | 说明 |
|------|------|
| 目标 | 记录错误，分析模式，标记薄弱项 |
| 交付物 | 错题本、薄弱项报告、针对性练习 |
| 新增文件 | `src/error_tracking/` |
| 验证标准 | 同一词拼错 3 次被标记为薄弱；同类语法错 5 次被识别为模式 |

### Phase 7 — 动态调整

| 项目 | 说明 |
|------|------|
| 目标 | 综合所有数据，自动调整教学计划 |
| 交付物 | 计划根据学习数据实时更新 |
| 新增文件 | `src/adjustment/` |
| 验证标准 | 正确率低时自动插入复习；正确率高时加速进度 |
| 说明 | 基本不写新逻辑，整合 Phase 4/5/6 的数据 |

### 阶段依赖关系

```
Phase 0 ──→ Phase 1 ──→ Phase 1.5 ──→ Phase 2 ──→ Phase 3 ──→ Phase 4
                                                     │
                                                     ├──→ Phase 5
                                                     ├──→ Phase 6
                                                     └──→ Phase 7 (依赖 4,5,6)
```

### 风险与注意事项

| Phase | 风险 | 应对策略 |
|-------|------|---------|
| Phase 1 | OCR 质量差 | 宁可手动修正 JSON，不要带病上线 |
| Phase 2 | LLM 教学效果不好 | 这是最重要的验证点，效果不好需调整方向 |
| Phase 3 | 评估题库覆盖不全 | 先覆盖核心语法点，后续迭代补充 |
| Phase 5 | 复习队列爆炸 | 严格控制每日复习上限 |

### 每个 Phase 完成检查清单

1. 能独立运行吗？
2. 有没有跳过未实现的接口？（有 = 技术债）
3. 代码能看懂吗？
4. 下一个 Phase 能否基于现有接口直接开发？

---

## 10. 依赖清单

### 主应用依赖

```
# requirements.txt

# Phase 0 - 地基 & LLM
PyMuPDF>=1.25.0                  # PDF 操作（也用于 Phase 1）

# Phase 1 - 教材处理
rapidocr-onnxruntime>=1.4.0      # OCR（PaddleOCR 模型 + ONNX 推理）
numpy>=1.24.0                    # 基础计算

# Phase 1.5 - 检索（运行时加载索引）
faiss-cpu>=1.9.0                 # 向量存储

# Phase 3 - 数据库（标准库内置，无需安装）
# sqlite3                        # Python 标准库

# LLM SDK（按需安装）
anthropic>=0.40.0                # Claude（可选）
openai>=1.50.0                   # OpenAI（可选）
httpx>=0.27.0                    # HTTP 客户端（Ollama 等用）

# 配置
pyyaml>=6.0                     # YAML 配置读取
```

### embed_tool 独立依赖（服务器）

```
# embed_tool/requirements.txt

FlagEmbedding>=1.2.0             # BGE-M3 模型
faiss-cpu>=1.9.0                 # FAISS 索引构建
numpy>=1.24.0
pyyaml>=6.0
```

---

## 附录 A：核心数据流

### 一次完整学习循环

```
学习者打开 Agent
    │
    ▼
[1] 检查是否有到期复习
    ReviewScheduler 拉取复习队列
    │
    ▼
[2] 复习环节（遗忘曲线驱动）
    每道题作答 → 记录对错 → 更新 ReviewItem 间隔
    出错的 → 写入 ErrorRecord → 更新薄弱项
    │
    ▼
[3] 判断今日 session 类型
    PlanAdjuster 决策：review_only / remedial / new_lesson / mixed
    │
    ▼
[4] 执行教学 session
    授课 → 练习 → 测验
    每道题作答 → 实时记录错误
    │
    ▼
[5] Session 结束，触发 PlanAdjuster
    分析本次正确率 + 近期趋势 + 错误模式
    生成明日计划调整
    如发现严重薄弱项 → 插入针对性训练到明日计划
    │
    ▼
[6] 更新 LearnerProfile
    能力雷达、掌握矩阵
    │
    ▼
[7] 展示今日学习报告 + 明日预告
```

---

## 附录 B：教材向量化构建流程

```
第一次（服务器上，一次性）：

  1. 服务器安装依赖：pip install -r embed_tool/requirements.txt
  2. 将 data/textbooks/ 拷贝到服务器
  3. 运行：
     python embed_tool/main.py \
       --input data/textbooks/ \
       --output data/index/ \
       --model BAAI/bge-m3
  4. 等待 10-20 分钟
  5. 将 data/index/ 拷贝回本地（两个文件，几 MB）

日常使用（本地）：

  1. 应用启动时加载 data/index/（毫秒级）
  2. 用户提问 → 调 API 将问题向量化 → 本地 FAISS 检索 → 返回结果
  3. 不需要本地运行 Embedding 模型
```
