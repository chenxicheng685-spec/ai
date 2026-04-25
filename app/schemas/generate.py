from typing import Literal

from pydantic import BaseModel, Field


class GenerateRequest(BaseModel):
    taskId: str = Field(..., min_length=1, description="Task identifier from Java service.")
    topic: str = Field(..., min_length=3, max_length=300, description="Research topic.")
    language: Literal["zh", "en"] = Field(default="zh")
    maxReferences: int = Field(default=20, ge=5, le=50)
    searchDepth: int = Field(default=10, ge=1, le=30)
    useExternalKnowledge: bool = Field(
        default=True,
        description="Whether to include persisted external KB chunks in retrieval.",
    )


class QueryPlan(BaseModel):
    topic: str
    queries: list[str]


class ReferenceCandidate(BaseModel):
    title: str
    url: str
    doi: str | None = None
    year: int | None = None
    source: str = "mock"
    abstract: str = ""
    score: float = 0.0
    matchedQuery: str | None = None


class ReferenceSummary(BaseModel):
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
    title: str
    url: str
    doi: str | None = None
    year: int | None = None
    source: str = "mock"


class InvalidReference(BaseModel):
    index: int
    title: str
    reason: str


class ReferenceValidation(BaseModel):
    totalReferences: int
    validDoiCount: int
    validUrlCount: int
    invalidReferenceCount: int
    invalidReferences: list[InvalidReference] = Field(default_factory=list)


class EvidenceItem(BaseModel):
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
    claimId: str
    section: str
    claimText: str
    evidenceIds: list[str] = Field(default_factory=list)
    lineNumber: int | None = None
    spanStart: int | None = None
    spanEnd: int | None = None


class GroundingValidation(BaseModel):
    claimsTotal: int
    groundedClaims: int
    ungroundedClaims: int
    groundedRatio: float


class KBDocumentInput(BaseModel):
    title: str = Field(..., min_length=3, max_length=500)
    content: str = Field(..., min_length=30)
    url: str = ""
    doi: str | None = None
    year: int | None = None
    source: str = "external"


class KBIngestRequest(BaseModel):
    documents: list[KBDocumentInput] = Field(..., min_length=1, max_length=200)


class KBIngestResponse(BaseModel):
    status: Literal["success", "failed"]
    ingestedDocuments: int
    persistedChunks: int
    totalChunks: int
    totalPapers: int
    storagePath: str


class KBStatsResponse(BaseModel):
    status: Literal["success"]
    totalChunks: int
    totalPapers: int
    storagePath: str


class RunTraceStep(BaseModel):
    step: str
    tool: str
    status: Literal["success", "failed"]
    durationMs: int = Field(default=0, ge=0)
    inputSummary: str | None = None
    outputSummary: str | None = None
    error: str | None = None
    state: dict[str, int | float | str | bool] = Field(default_factory=dict)


class RunTrace(BaseModel):
    mode: str = "react-lite"
    totalDurationMs: int = Field(default=0, ge=0)
    steps: list[RunTraceStep] = Field(default_factory=list)


class GenerateResponse(BaseModel):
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
    runTrace: RunTrace | None = None
