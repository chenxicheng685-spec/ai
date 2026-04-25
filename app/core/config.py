from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict # type: ignore


class Settings(BaseSettings):
    app_name: str = "LitAgent Agent Service"
    app_env: str = "dev"
    default_language: str = "zh"
    default_max_references: int = 20
    default_search_depth: int = 10
    request_timeout_seconds: int = 30
    planner_min_queries: int = 3
    planner_max_queries: int = 5
    search_mode: str = "mock"
    search_fallback_to_mock: bool = True
    arxiv_base_url: str = "https://export.arxiv.org/api/query"
    arxiv_max_results_per_query: int = 8
    fetch_fulltext_enabled: bool = True
    fetch_timeout_seconds: int = 20
    fetch_max_chars: int = 24000
    fetch_min_fulltext_chars: int = 1500
    fetch_user_agent: str = "LitAgent/0.1 (+local)"
    fetch_html_use_trafilatura: bool = True
    fetch_pdf_enabled: bool = True
    fetch_pdf_max_pages: int = 24
    fetch_pdf_max_bytes: int = 15728640
    search_min_score: float = 1.2
    topic_filter_min_keep: int = 3
    enable_domain_constraint_filter: bool = True
    domain_constraint_min_keep: int = 3
    quality_gate_enabled: bool = True
    quality_min_evidence_score: float = 0.2
    quality_min_references_keep: int = 4
    quality_min_evidence_keep: int = 4
    claim_match_strict_paper: bool = True
    claim_match_min_score: float = 0.2
    claim_match_fuzzy_min_score: float = 0.65
    claim_match_min_token_overlap_ratio: float = 0.55
    rag_chunk_max_chars: int = 600
    rag_chunk_overlap_chars: int = 120
    rag_top_k: int = 8
    rag_per_paper_limit: int = 2
    rag_min_score: float = 0.05
    retrieval_mode: str = "lexical"
    vector_retrieval_enabled: bool = False
    vector_top_k: int = 16
    hybrid_alpha: float = 0.6
    embedding_model: str = "text-embedding-v4"
    embedding_dimensions: int = 1024
    embedding_batch_size: int = 10
    qdrant_url: str = "http://127.0.0.1:6333"
    qdrant_api_key: str = ""
    qdrant_collection: str = "litagent_chunks"
    qdrant_distance: str = "Cosine"
    qdrant_timeout_seconds: int = 20
    kb_enabled: bool = True
    kb_storage_path: str = "data/kb/chunks.jsonl"
    kb_load_limit: int = 2000
    agent_mode: str = "react-lite"
    enable_run_trace: bool = True
    react_min_references: int = 8
    react_max_iterations: int = 2
    react_force_decider: bool = False
    react_decider_mode: str = "rule"
    qwen_api_key: str = ""
    qwen_model: str = "qwen-max"
    qwen_base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    qwen_temperature: float = 0.2
    qwen_max_output_tokens: int = 400

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
