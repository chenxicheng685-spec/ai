"""
模块说明：
- 职责：RAG 检索增强模块，负责分块、索引、召回、混合排序。
- 数据结构：
  - Chunker，以方法行为为主。
- 参数注入：通过 `get_settings` 注入环境配置参数。
- 主要入口：
  - _build_chunk_id
  - Chunker
"""


import hashlib

from app.core.config import get_settings
from app.schemas.generate import DocumentChunk, FetchedDocument


def _build_chunk_id(paper_id: str, order: int, text: str) -> str:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - paper_id: str，默认=无默认值，说明：由调用方提供的业务参数。
      - order: int，默认=无默认值，说明：由调用方提供的业务参数。
      - text: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：str
    - 执行步骤：
      1. 表达式执行：'Internal helper for "app/rag/chunker.py".'
      2. 变量赋值：seed <- f'{paper_id}|{order}|{text[:80]}'.encode('utf-8', errors='ignore')
      3. 结果返回：return hashlib.sha1(seed).hexdigest()[:20]
    """


    seed = f"{paper_id}|{order}|{text[:80]}".encode("utf-8", errors="ignore")
    return hashlib.sha1(seed).hexdigest()[:20]


class Chunker:
    """
    类说明：
    - 作用：业务类，封装状态与相关方法。
    - 数据结构：
      - 本类主要通过方法行为表达逻辑，字段较少或动态生成。
    - 参数注入：实例化参数由调用方构造并传入。
    """


    def __init__(self) -> None:
        """
        函数说明：
        - 作用：内部辅助函数，被同模块核心流程调用。
        - 参数注入：
          - 构造函数参数由实例化调用方注入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
        - 输出数据结构：None
        - 执行步骤：
          1. 表达式执行：'Internal helper for "app/rag/chunker.py".'
          2. 变量赋值：self.settings <- get_settings()
        """


        self.settings = get_settings()

    def chunk_documents(self, documents: list[FetchedDocument]) -> list[DocumentChunk]:
        """
        函数说明：
        - 作用：RAG 处理函数，承担分块/召回/排序等检索增强步骤。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - documents: list[FetchedDocument]，默认=无默认值，说明：抓取后的文档集合。
        - 输出数据结构：list[DocumentChunk]
        - 执行步骤：
          1. 表达式执行：'Method "chunk_documents" of class "Chunker".'
          2. AnnAssign 语句
          3. 变量赋值：max_chars <- max(120, self.settings.rag_chunk_max_chars)
          4. 变量赋值：overlap <- max(0, min(self.settings.rag_chunk_overlap_chars, max_chars // 2))
          5. 变量赋值：stride <- max(1, max_chars - overlap)
          6. 循环处理：for document in documents
        """


        chunks: list[DocumentChunk] = []
        max_chars = max(120, self.settings.rag_chunk_max_chars)
        overlap = max(0, min(self.settings.rag_chunk_overlap_chars, max_chars // 2))
        stride = max(1, max_chars - overlap)

        for document in documents:
            content = document.content.strip()
            if not content:
                continue
            if len(content) <= max_chars:
                chunks.append(
                    DocumentChunk(
                        chunkId=_build_chunk_id(document.paperId, 0, content),
                        paperId=document.paperId,
                        title=document.title,
                        url=document.url,
                        doi=document.doi,
                        year=document.year,
                        source=document.source,
                        text=content,
                        order=0,
                    )
                )
                continue

            order = 0
            start = 0
            while start < len(content):
                end = min(len(content), start + max_chars)
                text = content[start:end].strip()
                if text:
                    chunks.append(
                        DocumentChunk(
                            chunkId=_build_chunk_id(document.paperId, order, text),
                            paperId=document.paperId,
                            title=document.title,
                            url=document.url,
                            doi=document.doi,
                            year=document.year,
                            source=document.source,
                            text=text,
                            order=order,
                        )
                    )
                    order += 1
                if end >= len(content):
                    break
                start += stride
        return chunks

