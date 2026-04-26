"""
模块说明：
- 职责：RAG 检索增强模块，负责分块、索引、召回、混合排序。
- 数据结构：
  - KnowledgeBaseStore，以方法行为为主。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - KnowledgeBaseStore
"""


from __future__ import annotations

import json
from pathlib import Path
from threading import Lock

from app.schemas.generate import DocumentChunk


class KnowledgeBaseStore:
    """
    类说明：
    - 作用：业务类，封装状态与相关方法。
    - 数据结构：
      - 本类主要通过方法行为表达逻辑，字段较少或动态生成。
    - 参数注入：实例化参数由调用方构造并传入。
    """


    def __init__(self, storage_path: str) -> None:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 构造函数参数由实例化调用方注入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - storage_path: str，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：None
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/rag/kb_store.py".'
          2. 变量赋值：self.path <- Path(storage_path)
          3. 变量赋值：self._lock <- Lock()
        """


        self.path = Path(storage_path)
        self._lock = Lock()

    def _ensure_parent_dir(self) -> None:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
        - 输出数据结构：None
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/rag/kb_store.py".'
          2. 表达式执行：self.path.parent.mkdir(parents=True, exist_ok=True)
        """


        self.path.parent.mkdir(parents=True, exist_ok=True)

    def _read_existing_chunk_ids(self) -> set[str]:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
        - 输出数据结构：set[str]
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/rag/kb_store.py".'
          2. 条件判断：if not self.path.exists()
          3. AnnAssign 语句
          4. 上下文管理：with 资源上下文执行
          5. 结果返回：return chunk_ids
        """


        if not self.path.exists():
            return set()

        chunk_ids: set[str] = set()
        with self.path.open("r", encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                try:
                    payload = json.loads(line)
                except json.JSONDecodeError:
                    continue
                chunk_id = payload.get("chunkId")
                if isinstance(chunk_id, str) and chunk_id:
                    chunk_ids.add(chunk_id)
        return chunk_ids

    def upsert_chunks(self, chunks: list[DocumentChunk]) -> int:
        """
        函数说明：
        - 作用：RAG 处理函数，承担分块/召回/排序等检索增强步骤。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - chunks: list[DocumentChunk]，默认=无默认值，说明：文档分块结果集合。
        - 输出数据结构：int
        - 执行步骤：
          1. 表达式执行：'Append new chunks that are not already present by chunkId.'
          2. 条件判断：if not chunks
          3. 上下文管理：with 资源上下文执行
        """

        if not chunks:
            return 0

        with self._lock:
            self._ensure_parent_dir()
            existing_ids = self._read_existing_chunk_ids()
            added = 0
            with self.path.open("a", encoding="utf-8") as handle:
                for chunk in chunks:
                    if chunk.chunkId in existing_ids:
                        continue
                    handle.write(json.dumps(chunk.model_dump(), ensure_ascii=False) + "\n")
                    existing_ids.add(chunk.chunkId)
                    added += 1
            return added

    def load_chunks(self, limit: int | None = None) -> list[DocumentChunk]:
        """
        函数说明：
        - 作用：RAG 处理函数，承担分块/召回/排序等检索增强步骤。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - limit: int | None，默认=None，说明：数量上限控制参数。
        - 输出数据结构：list[DocumentChunk]
        - 执行步骤：
          1. 表达式执行：'Method "load_chunks" of class "KnowledgeBaseStore".'
          2. 条件判断：if not self.path.exists()
          3. 变量赋值：capped_limit <- None if limit is None else max(1, limit)
          4. AnnAssign 语句
          5. 上下文管理：with 资源上下文执行
          6. 条件判断：if capped_limit is None
        """


        if not self.path.exists():
            return []

        capped_limit = None if limit is None else max(1, limit)
        chunks: list[DocumentChunk] = []
        with self.path.open("r", encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                try:
                    payload = json.loads(line)
                    chunks.append(DocumentChunk.model_validate(payload))
                except Exception:
                    continue
        if capped_limit is None:
            return chunks
        if len(chunks) <= capped_limit:
            return chunks
        # Keep the newest subset by tail slicing because JSONL appends in order.
        return chunks[-capped_limit:]

    def stats(self) -> dict[str, int]:
        """
        函数说明：
        - 作用：RAG 处理函数，承担分块/召回/排序等检索增强步骤。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
        - 输出数据结构：dict[str, int]
        - 执行步骤：
          1. 表达式执行：'Method "stats" of class "KnowledgeBaseStore".'
          2. 变量赋值：chunks <- self.load_chunks()
          3. 结果返回：return {'totalChunks': len(chunks), 'totalPapers': len({chunk.paperId for chunk in chunks})}
        """


        chunks = self.load_chunks()
        return {
            "totalChunks": len(chunks),
            "totalPapers": len({chunk.paperId for chunk in chunks}),
        }

