# AI English Coach - 任务进度跟进表

> 最后更新：2026-04-09
> 状态说明：⬜ 未开始 | 🔵 进行中 | ✅ 已完成 | ⚠️ 阻塞 | ❌ 取消

---

## Phase 0 — 地基

| # | 任务 | 状态 | 产出物 | 完成日期 | 备注 |
|---|------|------|--------|----------|------|
| 0.1 | 创建项目目录结构 | ✅ | 完整目录树 | 2026-04-09 | 参照 DESIGN.md §8 |
| 0.2 | 创建 requirements.txt | ✅ | requirements.txt | 2026-04-09 | |
| 0.3 | 创建 config.yaml 配置文件 | ✅ | config.yaml | 2026-04-09 | |
| 0.4 | 实现 config.py 配置加载模块 | ✅ | src/config.py | 2026-04-09 | 读取 YAML 配置 |
| 0.5 | 实现 LLMProvider 抽象接口 | ✅ | src/llm/base.py | 2026-04-09 | chat / generate / get_context_limit |
| 0.6 | 实现 Ollama Provider | ✅ | src/llm/providers/ollama.py | 2026-04-09 | 第一个 provider |
| 0.7 | 实现 main.py 入口 | ✅ | main.py | 2026-04-09 | 调通 LLM，打印回复 |
| 0.8 | 编写 LLM 层单元测试 | ✅ | tests/test_llm.py | 2026-04-09 | 7 个测试全部通过 |
| 0.9 | **Phase 0 验证** | ✅ | | 2026-04-09 | `python main.py` 调通 LLM |

**Phase 0 里程碑：应用能启动，能和 LLM 对话**

---

## Phase 1 — 教材结构化

| # | 任务 | 状态 | 产出物 | 完成日期 | 备注 |
|---|------|------|--------|----------|------|
| 1.1 | 实现教材数据模型 | ⬜ | src/textbook/models.py | | Lesson, Vocabulary, Exercise 等 |
| 1.2 | 实现 PyMuPDF 文字提取 | ⬜ | src/textbook/text_extractor.py | | 文字版 PDF 直接提取 |
| 1.3 | 实现 PDF 页面转图片 | ⬜ | src/textbook/text_extractor.py | | 扫描页转图片供 OCR 用 |
| 1.4 | 实现 RapidOCR 封装 | ⬜ | src/textbook/ocr_extractor.py | | ONNX 推理，中英文 |
| 1.5 | 实现文字版/扫描版自动检测 | ⬜ | src/textbook/parser.py | | 逐页判断，阈值 50 字符 |
| 1.6 | 实现文本清洗模块 | ⬜ | src/textbook/cleaner.py | | 去页码、页眉、多余空白 |
| 1.7 | 实现课文边界切分 | ⬜ | src/textbook/splitter.py | | 检测 Lesson/Unit 标记 |
| 1.8 | 实现 LLM 结构化对齐 | ⬜ | src/textbook/structurer.py | | 原始文本 → 标准 JSON |
| 1.9 | 实现 parser 主调度 | ⬜ | src/textbook/parser.py | | 串联提取→清洗→切分→结构化 |
| 1.10 | 处理新概念英语 PDF | ⬜ | data/textbooks/new_concept_en/ | | 全部册数 |
| 1.11 | 处理语法新思维 PDF | ⬜ | data/textbooks/grammar_thinking/ | | |
| 1.12 | 人工校验结构化数据质量 | ⬜ | 校验报告 | | 抽查 10% 页面 |
| 1.13 | 编写教材处理测试 | ⬜ | tests/test_textbook.py | | |
| 1.14 | **Phase 1 验证** | ⬜ | | | 输出 JSON 完整准确 |

**Phase 1 里程碑：教材 PDF 全部转化为结构化 JSON**

---

## Phase 1.5 — 向量化 & RAG 检索引擎

| # | 任务 | 状态 | 产出物 | 完成日期 | 备注 |
|---|------|------|--------|----------|------|
| 1.5.1 | 实现 EmbeddingProvider 抽象接口 | ⬜ | src/embedding/base.py | | embed / embed_query |
| 1.5.2 | 实现 BGE-M3 本地 Provider | ⬜ | src/embedding/bge_m3.py | | 服务器构建用 |
| 1.5.3 | 实现 OpenAI 兼容 Embedding Provider | ⬜ | src/embedding/openai_emb.py | | 查询用 |
| 1.5.4 | 实现 Ollama Embedding Provider | ⬜ | src/embedding/ollama_emb.py | | 离线降级用 |
| 1.5.5 | 实现文本切分器 (chunker) | ⬜ | embed_tool/chunker.py | | 课文/词汇/语法/练习分别切分 |
| 1.5.6 | 实现向量化引擎 | ⬜ | embed_tool/embedder.py | | 批量 embedding |
| 1.5.7 | 实现 FAISS 索引构建器 | ⬜ | embed_tool/indexer.py | | 构建 + 保存索引 |
| 1.5.8 | 实现 embed_tool CLI 入口 | ⬜ | embed_tool/main.py | | 独立可执行工具 |
| 1.5.9 | 在服务器构建教材索引 | ⬜ | data/index/ | | 拷贝回本地 |
| 1.5.10 | 实现本地 FAISS 加载与检索 | ⬜ | src/retrieval/vector_store.py | | 加载索引 + 相似度搜索 |
| 1.5.11 | 实现元数据过滤检索 | ⬜ | src/retrieval/searcher.py | | 按类型/课文/语法点过滤 |
| 1.5.12 | 编写检索测试 | ⬜ | tests/test_embedding.py | | |
| 1.5.13 | **Phase 1.5 验证** | ⬜ | | | 检索"现在完成时"返回相关课文 |

**Phase 1.5 里程碑：教材向量索引构建完成，跨课检索可用**

---

## Phase 2 — 单课教学

| # | 任务 | 状态 | 产出物 | 完成日期 | 备注 |
|---|------|------|--------|----------|------|
| 2.1 | 设计授课 Prompt 模板 | ⬜ | prompts/teach_lesson.md | | 课文讲解/词汇/语法/练习 |
| 2.2 | 设计练习生成 Prompt 模板 | ⬜ | prompts/generate_exercise.md | | |
| 2.3 | 实现 Prompt 模板加载 | ⬜ | src/teaching/prompt_templates.py | | |
| 2.4 | 实现教材 JSON 读取 | ⬜ | src/teaching/teacher.py | | 读入单课数据 |
| 2.5 | 实现课文讲解流程 | ⬜ | src/teaching/teacher.py | | 展示→讲解→互动 |
| 2.6 | 实现词汇教学流程 | ⬜ | src/teaching/teacher.py | | 词义/音标/例句/拼写 |
| 2.7 | 实现语法教学流程 | ⬜ | src/teaching/teacher.py | | 规则→课文实例→练习 |
| 2.8 | 实现练习题生成 | ⬜ | src/teaching/exercise_gen.py | | 基于当前课内容 |
| 2.9 | 实现答案批改与反馈 | ⬜ | src/teaching/teacher.py | | 记录正确/错误 |
| 2.10 | 实现 CLI 单课教学交互 | ⬜ | main.py 更新 | | 选课→教学→练习→反馈 |
| 2.11 | 实际教学体验测试 | ⬜ | 测试报告 | | 作为学习者完整学一课 |
| 2.12 | Prompt 模板调优 | ⬜ | prompts/ 更新 | | 根据体验调整 |
| 2.13 | **Phase 2 验证** | ⬜ | | | 教学体验流畅，反馈准确 |

**Phase 2 里程碑：能完整地教一课书，练习+批改闭环**

---

## Phase 3 — 评估 + 计划

| # | 任务 | 状态 | 产出物 | 完成日期 | 备注 |
|---|------|------|--------|----------|------|
| 3.1 | 实现 SQLite 数据库封装 | ⬜ | src/storage/database.py | | 建表、CRUD |
| 3.2 | 创建数据库表结构 | ⬜ | src/storage/schema.sql | | 6 张表 |
| 3.3 | 设计评估题库 | ⬜ | src/assessment/question_bank.py | | 词汇/语法/阅读，分级 |
| 3.4 | 实现评估逻辑 | ⬜ | src/assessment/assessor.py | | 答题→计分→水平判定 |
| 3.5 | 实现水平分级算法 | ⬜ | src/assessment/assessor.py | | 分数→beginner~advanced |
| 3.6 | 实现计划数据模型 | ⬜ | src/planning/models.py | | Plan, DailySchedule |
| 3.7 | 实现教学计划生成 | ⬜ | src/planning/planner.py | | 水平+教材→N 周计划 |
| 3.8 | 实现计划存储与读取 | ⬜ | src/planning/planner.py | | 存入 SQLite |
| 3.9 | 实现 CLI 评估+计划流程 | ⬜ | main.py 更新 | | 评估→生成计划→展示 |
| 3.10 | 编写评估和计划测试 | ⬜ | tests/test_assessment.py | | |
| 3.11 | **Phase 3 验证** | ⬜ | | | 评估能区分水平，计划具体可执行 |

**Phase 3 里程碑：摸底评估完成，生成个性化教学计划**

---

## Phase 4 — 进度跟踪 + 计划执行

| # | 任务 | 状态 | 产出物 | 完成日期 | 备注 |
|---|------|------|--------|----------|------|
| 4.1 | 实现学习者画像数据结构 | ⬜ | src/tracking/learner_profile.py | | 能力雷达、掌握矩阵 |
| 4.2 | 实现 Session 记录 | ⬜ | src/tracking/tracker.py | | 每次学习记录存入 DB |
| 4.3 | 实现进度追踪核心 | ⬜ | src/tracking/tracker.py | | 更新已完成课程、统计 |
| 4.4 | 实现掌握矩阵更新 | ⬜ | src/tracking/tracker.py | | 知识点→掌握程度 |
| 4.5 | 实现每日计划读取 | ⬜ | src/tracking/tracker.py | | 读取今日应学内容 |
| 4.6 | 实现 CLI 每日学习入口 | ⬜ | main.py 更新 | | "今天是第 N 天，学习第 X 课" |
| 4.7 | 实现学习报告展示 | ⬜ | main.py 更新 | | 今日学习报告 + 明日预告 |
| 4.8 | 编写进度跟踪测试 | ⬜ | tests/test_tracking.py | | |
| 4.9 | **Phase 4 验证** | ⬜ | | | 连续使用 3 天，进度连贯 |

**Phase 4 里程碑：按计划推进，学习进度持久化**

---

## Phase 5 — 遗忘曲线复习

| # | 任务 | 状态 | 产出物 | 完成日期 | 备注 |
|---|------|------|--------|----------|------|
| 5.1 | 实现 ReviewItem 数据模型 | ⬜ | src/review/models.py | | SM-2 参数 |
| 5.2 | 实现 SM-2 核心算法 | ⬜ | src/review/scheduler.py | | 间隔计算、难度因子更新 |
| 5.3 | 实现复习队列生成 | ⬜ | src/review/scheduler.py | | 按优先级排序、控制每日量 |
| 5.4 | 实现复习结果处理 | ⬜ | src/review/session.py | | 评分→更新间隔 |
| 5.5 | 实现新课学习后自动入队 | ⬜ | src/review/scheduler.py | | 学完的词汇/语法自动加入复习 |
| 5.6 | 实现 CLI 复习交互 | ⬜ | main.py 更新 | | 每日复习队列展示 |
| 5.7 | 编写 SM-2 算法测试 | ⬜ | tests/test_review.py | | 模拟时间流逝验证调度 |
| 5.8 | **Phase 5 验证** | ⬜ | | | 答对间隔拉长，答错缩短 |

**Phase 5 里程碑：遗忘曲线复习系统运行，间隔调度正确**

---

## Phase 6 — 错误追踪 + 薄弱项分析

| # | 任务 | 状态 | 产出物 | 完成日期 | 备注 |
|---|------|------|--------|----------|------|
| 6.1 | 实现 ErrorRecord 数据模型 | ⬜ | src/error_tracking/models.py | | 错误分类体系 |
| 6.2 | 实现错误记录器 | ⬜ | src/error_tracking/recorder.py | | 每次作答错误自动记录 |
| 6.3 | 实现错误模式分析器 | ⬜ | src/error_tracking/analyzer.py | | 高频语法错/反复拼写错/母语干扰 |
| 6.4 | 实现薄弱项标记 | ⬜ | src/error_tracking/analyzer.py | | 连续 N 次错误→标记薄弱 |
| 6.5 | 实现薄弱项训练生成 | ⬜ | src/error_tracking/weak_point_trainer.py | | 针对性练习题（LLM 生成） |
| 6.6 | 实现错题本展示 | ⬜ | main.py 更新 | | CLI 查看错题和薄弱项报告 |
| 6.7 | 编写错误分析测试 | ⬜ | tests/test_error_analyzer.py | | |
| 6.8 | **Phase 6 验证** | ⬜ | | | 错误模式识别准确，训练有针对性 |

**Phase 6 里程碑：错误追踪完整，薄弱项可识别可训练**

---

## Phase 7 — 动态调整

| # | 任务 | 状态 | 产出物 | 完成日期 | 备注 |
|---|------|------|--------|----------|------|
| 7.1 | 实现调整规则配置 | ⬜ | src/adjustment/rules.py | | 触发条件可配置 |
| 7.2 | 实现 PlanAdjuster 核心逻辑 | ⬜ | src/adjustment/plan_adjuster.py | | 综合进度+复习+错误数据 |
| 7.3 | 实现 Session 类型自动决策 | ⬜ | src/adjustment/plan_adjuster.py | | review/remedial/new/mixed |
| 7.4 | 实现计划自动更新 | ⬜ | src/adjustment/plan_adjuster.py | | 调整结果写回 DB |
| 7.5 | 整合到每日学习流程 | ⬜ | main.py 更新 | | Session 结束自动触发调整 |
| 7.6 | 编写动态调整测试 | ⬜ | tests/test_adjustment.py | | |
| 7.7 | **Phase 7 验证** | ⬜ | | | 正确率低→自动插入复习；高→加速 |

**Phase 7 里程碑：教学计划可根据学习数据自动调整**

---

## 额外 LLM Provider（按需实现）

| # | 任务 | 状态 | 产出物 | 完成日期 | 备注 |
|---|------|------|--------|----------|------|
| E.1 | 实现 Claude Provider | ⬜ | src/llm/providers/claude.py | | 使用 anthropic SDK |
| E.2 | 实现 OpenAI Provider | ⬜ | src/llm/providers/openai.py | | 使用 openai SDK |
| E.3 | 实现自定义 API Provider | ⬜ | src/llm/providers/custom.py | | OpenAI 兼容格式 |
| E.4 | 实现模型路由（可选） | ⬜ | src/llm/router.py | | 按任务复杂度选模型 |

---

## 汇总统计

| 阶段 | 总任务 | ✅ 已完成 | 🔵 进行中 | ⬜ 未开始 | 完成率 |
|------|--------|----------|----------|---------|--------|
| Phase 0 — 地基 | 9 | 9 | 0 | 0 | 100% |
| Phase 1 — 教材结构化 | 14 | 0 | 0 | 14 | 0% |
| Phase 1.5 — 向量化 | 13 | 0 | 0 | 13 | 0% |
| Phase 2 — 单课教学 | 13 | 0 | 0 | 13 | 0% |
| Phase 3 — 评估+计划 | 11 | 0 | 0 | 11 | 0% |
| Phase 4 — 进度跟踪 | 9 | 0 | 0 | 9 | 0% |
| Phase 5 — 遗忘曲线 | 8 | 0 | 0 | 8 | 0% |
| Phase 6 — 错误追踪 | 8 | 0 | 0 | 8 | 0% |
| Phase 7 — 动态调整 | 7 | 0 | 0 | 7 | 0% |
| 额外 Provider | 4 | 0 | 0 | 4 | 0% |
| **合计** | **96** | **9** | **0** | **87** | **9%** |

---

## 更新日志

| 日期 | 更新内容 |
|------|---------|
| 2026-04-09 | 创建任务进度跟进表，初始版本 |
| 2026-04-09 | Phase 0 全部完成（9/9），commit 6c20674 |
