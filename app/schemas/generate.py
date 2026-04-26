"""
模块说明：
- 职责：数据模型定义模块，约束请求/响应与内部结构字段。
- 数据结构：
  - GenerateRequest (继承 BaseModel)，字段示例：taskId: str, topic: str, language: Literal['zh', 'en'], maxReferences: int
  - QueryPlan (继承 BaseModel)，字段示例：topic: str, queries: list[str]
  - ReferenceCandidate (继承 BaseModel)，字段示例：title: str, url: str, doi: str | None, year: int | None
  - ReferenceSummary (继承 BaseModel)，字段示例：title: str, method: str, contribution: str, conclusion: str
  - FetchedDocument (继承 BaseModel)，字段示例：paperId: str, title: str, url: str, doi: str | None
  - DocumentChunk (继承 BaseModel)，字段示例：chunkId: str, paperId: str, title: str, url: str
- 参数注入：通过 Pydantic `Field` 注入字段约束与默认值。
- 主要入口：
  - GenerateRequest
  - QueryPlan
  - ReferenceCandidate
  - ReferenceSummary
  - FetchedDocument
  - DocumentChunk
  - ReferenceItem
  - InvalidReference
"""


from typing import Literal

from pydantic import BaseModel, Field


class GenerateRequest(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - taskId: str
      - topic: str
      - language: Literal['zh', 'en']
      - maxReferences: int
      - searchDepth: int
      - useExternalKnowledge: bool
      - useMemory: bool
      - writeMemory: bool
    - 参数注入：实例化参数由调用方构造并传入。
    """


    taskId: str = Field(..., min_length=1, description="Task identifier from Java service.")
    topic: str = Field(..., min_length=3, max_length=300, description="Research topic.")
    language: Literal["zh", "en"] = Field(default="zh")
    maxReferences: int = Field(default=20, ge=5, le=50)
    searchDepth: int = Field(default=10, ge=1, le=30)
    useExternalKnowledge: bool = Field(
        default=True,
        description="Whether to include persisted external KB chunks in retrieval.",
    )
    useMemory: bool = Field(
        default=True,
        description="Whether to recall and use persisted memory context for this run.",
    )
    writeMemory: bool = Field(
        default=True,
        description="Whether to write this run as episodic memory.",
    )
    memoryNamespace: str = Field(
        default="global",
        min_length=1,
        max_length=120,
        description="Memory namespace for multi-project or multi-user isolation.",
    )


class QueryPlan(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - topic: str
      - queries: list[str]
    - 参数注入：实例化参数由调用方构造并传入。
    """


    topic: str
    queries: list[str]


class ReferenceCandidate(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - title: str
      - url: str
      - doi: str | None
      - year: int | None
      - source: str
      - abstract: str
      - score: float
      - matchedQuery: str | None
    - 参数注入：实例化参数由调用方构造并传入。
    """


    title: str
    url: str
    doi: str | None = None
    year: int | None = None
    source: str = "mock"
    abstract: str = ""
    score: float = 0.0
    matchedQuery: str | None = None


class ReferenceSummary(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - title: str
      - method: str
      - contribution: str
      - conclusion: str
      - limitation: str
      - citation: str
      - url: str
      - doi: str | None
    - 参数注入：实例化参数由调用方构造并传入。
    """


    title: str
    method: str
    contribution: str
    conclusion: str
    limitation: str
    citation: str
    url: str
    doi: str | None = None
    year: int | None = None
    source: str = "mock"


class FetchedDocument(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - paperId: str
      - title: str
      - url: str
      - doi: str | None
      - year: int | None
      - source: str
      - content: str
      - contentSource: str
    - 参数注入：实例化参数由调用方构造并传入。
    """


    paperId: str
    title: str
    url: str
    doi: str | None = None
    year: int | None = None
    source: str = "mock"
    content: str
    contentSource: str = "abstract"
    contentLength: int = 0


class DocumentChunk(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - chunkId: str
      - paperId: str
      - title: str
      - url: str
      - doi: str | None
      - year: int | None
      - source: str
      - text: str
    - 参数注入：实例化参数由调用方构造并传入。
    """


    chunkId: str
    paperId: str
    title: str
    url: str
    doi: str | None = None
    year: int | None = None
    source: str = "mock"
    text: str
    order: int = 0


class ReferenceItem(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - title: str
      - url: str
      - doi: str | None
      - year: int | None
      - source: str
    - 参数注入：实例化参数由调用方构造并传入。
    """


    title: str
    url: str
    doi: str | None = None
    year: int | None = None
    source: str = "mock"


class InvalidReference(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - index: int
      - title: str
      - reason: str
    - 参数注入：实例化参数由调用方构造并传入。
    """


    index: int
    title: str
    reason: str


class ReferenceValidation(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - totalReferences: int
      - validDoiCount: int
      - validUrlCount: int
      - invalidReferenceCount: int
      - invalidReferences: list[InvalidReference]
    - 参数注入：实例化参数由调用方构造并传入。
    """


    totalReferences: int
    validDoiCount: int
    validUrlCount: int
    invalidReferenceCount: int
    invalidReferences: list[InvalidReference] = Field(default_factory=list)


class EvidenceItem(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - chunkId: str
      - paperId: str
      - title: str
      - url: str
      - doi: str | None
      - year: int | None
      - source: str
      - query: str
    - 参数注入：实例化参数由调用方构造并传入。
    """


    chunkId: str
    paperId: str
    title: str
    url: str
    doi: str | None = None
    year: int | None = None
    source: str = "mock"
    query: str
    score: float
    snippet: str
    retrievalMethod: str | None = None


class ClaimEvidenceLink(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - claimId: str
      - section: str
      - claimText: str
      - evidenceIds: list[str]
      - lineNumber: int | None
      - spanStart: int | None
      - spanEnd: int | None
    - 参数注入：实例化参数由调用方构造并传入。
    """


    claimId: str
    section: str
    claimText: str
    evidenceIds: list[str] = Field(default_factory=list)
    lineNumber: int | None = None
    spanStart: int | None = None
    spanEnd: int | None = None


class GroundingValidation(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - claimsTotal: int
      - groundedClaims: int
      - ungroundedClaims: int
      - groundedRatio: float
    - 参数注入：实例化参数由调用方构造并传入。
    """


    claimsTotal: int
    groundedClaims: int
    ungroundedClaims: int
    groundedRatio: float


class MemoryRecallItem(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - memoryId: str
      - namespace: str
      - topic: str
      - language: str
      - summary: str
      - queryHints: list[str]
      - score: float
      - createdAt: str
    - 参数注入：实例化参数由调用方构造并传入。
    """


    memoryId: str
    namespace: str
    topic: str
    language: str
    summary: str
    queryHints: list[str] = Field(default_factory=list)
    score: float
    createdAt: str


class MemorySummary(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - enabled: bool
      - namespace: str
      - recalledCount: int
      - writtenCount: int
      - queryHintCount: int
      - recalled: list[MemoryRecallItem]
    - 参数注入：实例化参数由调用方构造并传入。
    """


    enabled: bool
    namespace: str
    recalledCount: int = 0
    writtenCount: int = 0
    queryHintCount: int = 0
    recalled: list[MemoryRecallItem] = Field(default_factory=list)


class KBDocumentInput(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - title: str
      - content: str
      - url: str
      - doi: str | None
      - year: int | None
      - source: str
    - 参数注入：实例化参数由调用方构造并传入。
    """


    title: str = Field(..., min_length=3, max_length=500)
    content: str = Field(..., min_length=30)
    url: str = ""
    doi: str | None = None
    year: int | None = None
    source: str = "external"


class KBIngestRequest(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - documents: list[KBDocumentInput]
    - 参数注入：实例化参数由调用方构造并传入。
    """


    documents: list[KBDocumentInput] = Field(..., min_length=1, max_length=200)


class KBIngestResponse(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - status: Literal['success', 'failed']
      - ingestedDocuments: int
      - persistedChunks: int
      - totalChunks: int
      - totalPapers: int
      - storagePath: str
    - 参数注入：实例化参数由调用方构造并传入。
    """


    status: Literal["success", "failed"]
    ingestedDocuments: int
    persistedChunks: int
    totalChunks: int
    totalPapers: int
    storagePath: str


class KBStatsResponse(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - status: Literal['success']
      - totalChunks: int
      - totalPapers: int
      - storagePath: str
    - 参数注入：实例化参数由调用方构造并传入。
    """


    status: Literal["success"]
    totalChunks: int
    totalPapers: int
    storagePath: str


class RunTraceStep(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - step: str
      - tool: str
      - status: Literal['success', 'failed']
      - durationMs: int
      - inputSummary: str | None
      - outputSummary: str | None
      - error: str | None
      - state: dict[str, int | float | str | bool]
    - 参数注入：实例化参数由调用方构造并传入。
    """


    step: str
    tool: str
    status: Literal["success", "failed"]
    durationMs: int = Field(default=0, ge=0)
    inputSummary: str | None = None
    outputSummary: str | None = None
    error: str | None = None
    state: dict[str, int | float | str | bool] = Field(default_factory=dict)


class RunTrace(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - mode: str
      - totalDurationMs: int
      - steps: list[RunTraceStep]
    - 参数注入：实例化参数由调用方构造并传入。
    """


    mode: str = "react-lite"
    totalDurationMs: int = Field(default=0, ge=0)
    steps: list[RunTraceStep] = Field(default_factory=list)


class StrategyDecisionRecord(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - stage: Literal['retrieval', 'evidence']
      - iteration: int
      - action: str
      - source: str
      - reason: str
      - confidence: float
      - decision: str | None
      - strategy: str | None
    - 参数注入：实例化参数由调用方构造并传入。
    """


    stage: Literal["retrieval", "evidence"]
    iteration: int = Field(default=1, ge=1)
    action: str
    source: str
    reason: str
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    decision: str | None = None
    strategy: str | None = None
    state: dict[str, int | float | str | bool] = Field(default_factory=dict)


class StrategyAudit(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - deciderMode: str
      - retrievalStopReason: str
      - retrievalIterations: int
      - retrieval: list[StrategyDecisionRecord]
      - evidence: list[StrategyDecisionRecord]
    - 参数注入：实例化参数由调用方构造并传入。
    """


    deciderMode: str
    retrievalStopReason: str
    retrievalIterations: int = Field(default=1, ge=1)
    retrieval: list[StrategyDecisionRecord] = Field(default_factory=list)
    evidence: list[StrategyDecisionRecord] = Field(default_factory=list)


class GenerateResponse(BaseModel):
    """
    类说明：
    - 作用：Pydantic 数据模型，用于请求/响应或内部对象结构校验。
    - 数据结构：
      - taskId: str
      - status: Literal['success', 'failed']
      - report: str
      - references: list[ReferenceItem]
      - referenceCount: int
      - tokenUsage: int
      - message: str | None
      - referenceValidation: ReferenceValidation | None
    - 参数注入：实例化参数由调用方构造并传入。
    """


    taskId: str
    status: Literal["success", "failed"]
    report: str
    references: list[ReferenceItem]
    referenceCount: int
    tokenUsage: int = 0
    message: str | None = None
    referenceValidation: ReferenceValidation | None = None
    evidence: list[EvidenceItem] = Field(default_factory=list)
    claimEvidenceMap: list[ClaimEvidenceLink] = Field(default_factory=list)
    groundingValidation: GroundingValidation | None = None
    memory: MemorySummary | None = None
    strategyAudit: StrategyAudit | None = None
    runTrace: RunTrace | None = None
