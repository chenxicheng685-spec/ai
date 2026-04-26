# LitAgent 逐文件使用说明书（Python 文件全覆盖）

本文目标是给新手一个“按文件定位功能”的说明手册。你不需要先读完全部代码，可以先从 API 到主流程，再按模块深入。

说明范围：
- `app/**/*.py`（运行时代码）
- `tests/**/*.py`（测试与验收）

---

## 1. 项目入口与总线

| 文件 | 作用 | 你什么时候看/改它 |
|---|---|---|
| `app/main.py` | FastAPI 应用入口，注册所有路由，统一默认 UTF-8 JSON 响应类。 | 启动服务、加新路由、中间件或全局配置时。 |
| `app/__init__.py` | 包标识文件。 | 通常不用改。 |

---

## 2. 配置与响应层

| 文件 | 作用 | 核心使用方式 |
|---|---|---|
| `app/core/config.py` | 全局配置中心（Pydantic Settings），读取 `.env` 并缓存。 | 新增配置项时在 `Settings` 中加字段；运行期通过 `get_settings()` 取值。 |
| `app/core/responses.py` | 自定义 `UTF8JSONResponse`，保证中文响应编码稳定。 | 出现响应编码问题时优先排查这里。 |
| `app/core/__init__.py` | 包标识文件。 | 通常不用改。 |

---

## 3. Schema（接口契约）

| 文件 | 作用 | 核心使用方式 |
|---|---|---|
| `app/schemas/generate.py` | `/generate`、`/kb/*` 等主业务数据模型。含 `GenerateRequest/GenerateResponse`、`RunTrace`、`GroundingValidation`、`MemorySummary`。 | 前后端字段不一致、Swagger 字段变更、响应扩展时改这里。 |
| `app/schemas/mcp.py` | MCP 接口模型，定义 tools/resources/rpc 的请求与响应格式。 | 调整 MCP 协议字段时改这里。 |
| `app/schemas/__init__.py` | 包标识文件。 | 通常不用改。 |

---

## 4. API 路由层（HTTP 接口）

| 文件 | 作用 | 典型请求 |
|---|---|---|
| `app/api/routes_health.py` | 健康检查接口。 | `GET /health` |
| `app/api/routes_generate.py` | 主生成接口，调用 orchestrator。 | `POST /generate` |
| `app/api/routes_kb.py` | 外部知识库写入与统计接口。支持向量入库。 | `POST /kb/ingest`, `GET /kb/stats` |
| `app/api/routes_memory.py` | 记忆模块接口。 | `GET /memory/stats`, `GET /memory/recall` |
| `app/api/routes_tools.py` | ToolRegistry 运行指标接口。 | `GET /tools/metrics`, `POST /tools/metrics/reset` |
| `app/api/routes_mcp.py` | MCP 风格统一入口（tools/resources/rpc）。 | `GET /mcp/tools`, `POST /mcp/call`, `POST /mcp/rpc` |
| `app/api/__init__.py` | 包标识文件。 | 通常不用改。 |

---

## 5. Orchestrator（单 Agent 主流程）

| 文件 | 作用 | 你会怎么用 |
|---|---|---|
| `app/orchestrator/pipeline.py` | 全流程编排器 `AgentOrchestrator`：规划、检索、重排、证据约束、写作、验证、记忆写回、runTrace。 | 这是最核心文件。新增流程步骤、调整优先级、改策略都在这里。 |
| `app/orchestrator/decision.py` | ReAct 决策引擎：决定继续检索、扩深度、降级策略、证据重排策略。支持 rule/qwen 模式。 | 想让 Agent 更“策略化”而非固定流水线时改这里。 |
| `app/orchestrator/planner.py` | 查询规划器：把 topic 拆成多查询。 | 改 query 生成质量、语言策略时。 |
| `app/orchestrator/runtime.py` | 全局 orchestrator 实例。 | 路由层调用统一实例，避免重复初始化。 |
| `app/orchestrator/__init__.py` | 包标识文件。 | 通常不用改。 |

---

## 6. Tool 层（可复用执行能力）

### 6.1 Tool 基础与执行框架

| 文件 | 作用 | 使用说明 |
|---|---|---|
| `app/tools/contract.py` | Tool Contract 与声明式步骤模型（`ToolContract`、`ToolPlanStep`）。 | 统一定义工具输入约束时使用。 |
| `app/tools/registry.py` | ToolRegistry v2：工具注册、执行、错误包装、指标统计、声明式计划执行。 | 想新增统一 metrics、trace 逻辑时优先改这里。 |
| `app/tools/__init__.py` | 包标识文件。 | 通常不用改。 |

### 6.2 检索/抓取/写作工具

| 文件 | 作用 | 使用说明 |
|---|---|---|
| `app/tools/search_tool.py` | 文献搜索工具，按配置切换 `mock/arxiv/hybrid` provider。 | 搜索行为和来源策略入口。 |
| `app/tools/fetch_tool.py` | 正文抓取工具：HTML/PDF/abstract 回退、结构化段落提取。 | 做“正文级 RAG”时最关键。 |
| `app/tools/summarize_tool.py` | 文献摘要结构化工具。 | 控制每篇 paper 的结构化摘要模板。 |
| `app/tools/write_tool.py` | 报告生成工具，负责 claim-evidence 绑定和引用编排。 | 报告质量、证据标签格式、落地约束在这里。 |
| `app/tools/search_utils.py` | 搜索相关函数：分词、扩展 query、主题锚点匹配、领域约束匹配。 | 主题相关性和领域过滤基础逻辑。 |

### 6.3 搜索 Provider

| 文件 | 作用 | 使用说明 |
|---|---|---|
| `app/tools/providers/base.py` | 搜索 provider 抽象基类。 | 新接入检索源先实现这里的接口。 |
| `app/tools/providers/mock_provider.py` | 本地 mock 检索源，保证可重复测试。 | CI/回归稳定性依赖它。 |
| `app/tools/providers/arxiv_provider.py` | arXiv 检索 provider（真实源）。 | 真实检索、线上主题探索时启用。 |
| `app/tools/providers/__init__.py` | 包标识文件。 | 通常不用改。 |

---

## 7. Service 层（质量与验证）

| 文件 | 作用 | 你会怎么用 |
|---|---|---|
| `app/services/dedup.py` | 候选文献去重 + 初步排序。 | 处理重复文献和源冲突优先级。 |
| `app/services/retrieval_reranker.py` | 引用候选重排（主题/来源/时间信号）。 | “检索质量升级”第一步改这里。 |
| `app/services/evidence_reranker.py` | 证据块重排，控制每 paper 限额。 | 提升 evidence Top-K 相关性。 |
| `app/services/quality_gate.py` | 输出质量门控：过滤低相关引用/证据并保底。 | 防止“看起来有证据但其实偏题”。 |
| `app/services/grounding_guard.py` | 硬约束校验：claim 必须有 evidence，检查证据链接和证据标签。 | 实现“未绑定 claim=0”的关键。 |
| `app/services/reference_validator.py` | DOI/URL 合法性校验。 | 引用质量统计与异常定位。 |
| `app/services/__init__.py` | 包标识文件。 | 通常不用改。 |

---

## 8. RAG 层（分块、检索、向量、混排）

| 文件 | 作用 | 使用说明 |
|---|---|---|
| `app/rag/chunker.py` | 文档分块，支持 overlap。 | 调整 chunk 粒度、控制信息密度。 |
| `app/rag/index_store.py` | 词法检索索引（内存级）与相似度计算。 | lexical 检索主逻辑。 |
| `app/rag/retriever.py` | EvidenceRetriever，支持多 query 融合（RRF）与 paper 多样性约束。 | 证据召回核心。 |
| `app/rag/embedding_client.py` | embedding 客户端（DashScope/Qwen 兼容接口）。 | 启用向量召回必须依赖。 |
| `app/rag/vector_store.py` | Qdrant 向量读写封装。 | 向量 upsert/search 问题排查入口。 |
| `app/rag/hybrid_ranker.py` | lexical + vector 混合排序融合。 | `RETRIEVAL_MODE=hybrid` 关键。 |
| `app/rag/kb_store.py` | 外部知识块 JSONL 持久化。 | 离线知识库的本地存储层。 |
| `app/rag/__init__.py` | 包标识文件。 | 通常不用改。 |

---

## 9. Skill 层（能力封装）

| 文件 | 作用 | 使用说明 |
|---|---|---|
| `app/skills/base.py` | Skill 描述模型与 handler 类型。 | 扩展 Skill 协议时。 |
| `app/skills/registry.py` | Skill 注册、执行、错误封装。 | 给 MCP 和 orchestrator 复用能力。 |
| `app/skills/factory.py` | 默认 skill 工厂：`plan.* / retrieve.* / compose.* / validate.* / agent.generate_report`。 | 增加新技能时从这里注册。 |
| `app/skills/__init__.py` | 包标识文件。 | 通常不用改。 |

---

## 10. MCP 层（协议适配）

| 文件 | 作用 | 使用说明 |
|---|---|---|
| `app/mcp/adapter.py` | MCPAdapter：把 SkillRegistry + ResourceRegistry 暴露成 MCP 风格能力。支持 `tools/list`、`tools/call`、`resources/list`、`resources/read`。 | 若要对接外部 MCP 客户端，优先看这里。 |
| `app/mcp/__init__.py` | 包标识文件。 | 通常不用改。 |

---

## 11. Memory 层（单 Agent 记忆）

| 文件 | 作用 | 使用说明 |
|---|---|---|
| `app/memory/store.py` | JSONL 记忆持久化，含去重写入、按 namespace 读取、统计。 | 存储结构和历史清理策略都在这。 |
| `app/memory/manager.py` | 记忆召回与写回策略，按词重叠/时效/语言打分并生成 query hints。 | 提升“同主题复用能力”时改这里。 |
| `app/memory/__init__.py` | 包标识文件。 | 通常不用改。 |

---

## 12. Eval 层（评测与验收）

| 文件 | 作用 | 使用说明 |
|---|---|---|
| `app/eval/regression_suite.py` | 回归评测主逻辑：生成质量、grounding、relevance、alignment、required tools。 | 每次改流程后评估是否回退。 |
| `app/eval/run_regression.py` | 回归评测 CLI 入口。 | `python -m app.eval.run_regression` |
| `app/eval/retrieval_eval_suite.py` | 检索严格评测：Recall@K、MRR@K、nDCG@K、Precision@K。 | 专门评估 RAG 召回和排序质量。 |
| `app/eval/run_retrieval_eval.py` | 检索评测 CLI 入口。 | `python -m app.eval.run_retrieval_eval` |
| `app/eval/__init__.py` | 包标识文件。 | 通常不用改。 |

---

## 13. Data 模块

| 文件 | 作用 | 使用说明 |
|---|---|---|
| `app/data/mock_corpus.py` | 本地 mock 语料与候选文献数据源。 | 做可重复调试、离线演示。 |
| `app/data/__init__.py` | 包标识文件。 | 通常不用改。 |

---

## 14. Tests（每个测试文件的真实意义）

### 14.1 测试总入口

| 文件 | 作用 |
|---|---|
| `tests/conftest.py` | 全局测试夹具与环境隔离（避免环境变量互相污染）。 |

### 14.2 Agent 与策略测试

| 文件 | 作用 |
|---|---|
| `tests/test_generate.py` | `/generate` 烟雾测试，验证主接口可成功返回核心字段。 |
| `tests/test_agent_strategy_loop.py` | Agent 状态迁移、失败重试与恢复逻辑测试。 |
| `tests/test_decision_engine.py` | ReAct 决策引擎规则分支、Qwen 回退分支测试。 |
| `tests/test_planner.py` | 查询规划器扩展行为测试。 |

### 14.3 检索与 RAG 测试

| 文件 | 作用 |
|---|---|
| `tests/test_search_tool.py` | mock/arxiv/hybrid 搜索模式与回退策略测试。 |
| `tests/test_rag_components.py` | fetch/chunk/retrieve 多阶段联测（含正文抓取回退）。 |
| `tests/test_vector_multi_query.py` | 向量多 query 融合检索测试。 |
| `tests/test_hybrid_ranker.py` | 混合排序融合逻辑测试。 |
| `tests/test_retrieval_reranker.py` | 候选文献 rerank 质量测试。 |
| `tests/test_evidence_reranker.py` | 证据块 rerank 与每 paper 限额测试。 |

### 14.4 质量门禁与约束测试

| 文件 | 作用 |
|---|---|
| `tests/test_quality_filters.py` | 主题锚点、领域约束、搜索评分过滤测试。 |
| `tests/test_quality_gate.py` | `quality_gate` 过滤与保底策略测试。 |
| `tests/test_grounding_guard.py` | claim-evidence 强约束测试（硬门禁）。 |
| `tests/test_write_tool_grounding.py` | 写作阶段 claim 绑定行为测试。 |
| `tests/test_reference_validator.py` | DOI/URL 校验测试。 |

### 14.5 工具、技能、MCP、API 测试

| 文件 | 作用 |
|---|---|
| `tests/test_tool_registry.py` | ToolRegistry 执行、失败包装、contract、声明式计划与指标测试。 |
| `tests/test_tools_api.py` | `/tools/metrics` 接口行为测试。 |
| `tests/test_skill_registry_layer.py` | Skill 注册执行与默认技能集完整性测试。 |
| `tests/test_mcp_api.py` | MCP tools/resources/rpc 接口全链路测试。 |
| `tests/test_health.py` | 健康检查接口测试。 |
| `tests/test_kb_api.py` | KB 接口测试。 |
| `tests/test_kb_store.py` | KB 存储读写与统计测试。 |
| `tests/test_memory_api.py` | Memory 接口测试。 |
| `tests/test_memory_module.py` | MemoryManager 写回/召回 + orchestrator 记忆流程测试。 |

### 14.6 评测工具测试

| 文件 | 作用 |
|---|---|
| `tests/test_regression_suite.py` | 回归评测器加载、评估、报告生成测试。 |
| `tests/test_retrieval_eval_suite.py` | 检索评测器（Recall@K/MRR@nDCG）测试。 |

---

## 15. 新手建议的“按文件阅读顺序”

1. `app/main.py`
2. `app/api/routes_generate.py`
3. `app/schemas/generate.py`
4. `app/orchestrator/pipeline.py`
5. `app/orchestrator/decision.py`
6. `app/tools/search_tool.py`
7. `app/tools/fetch_tool.py`
8. `app/rag/retriever.py`
9. `app/services/quality_gate.py`
10. `app/services/grounding_guard.py`
11. `app/skills/factory.py`
12. `app/mcp/adapter.py`
13. `app/memory/manager.py`
14. `app/eval/regression_suite.py`
15. `app/eval/retrieval_eval_suite.py`

---

## 16. 新手常用命令

```powershell
# 启动服务
.\.venv311\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000

# 单元测试
.\.venv311\Scripts\python.exe -m pytest -q

# 生成回归评测
.\.venv311\Scripts\python.exe -m app.eval.run_regression

# 检索评测（Recall@K / MRR@K / nDCG@K）
.\.venv311\Scripts\python.exe -m app.eval.run_retrieval_eval

# CI 本地门禁
powershell -ExecutionPolicy Bypass -File .\scripts\ci_gate.ps1
```

---

## 17. 下一版可扩展（如果你需要我继续写）

可继续补充为“逐函数级说明书”，每个文件增加：
- 输入参数逐字段解释
- 输出结构示例
- 典型错误与排查步骤
- 可直接复制的 Swagger 请求模板
- 与其它文件的调用链图

