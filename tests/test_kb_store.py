"""
模块说明：
- 职责：测试模块，通过断言验证业务行为与边界条件。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - _chunk
  - test_kb_store_upsert_load_and_stats
"""


from app.rag.kb_store import KnowledgeBaseStore
from app.schemas.generate import DocumentChunk


def _chunk(chunk_id: str, paper_id: str, text: str) -> DocumentChunk:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - chunk_id: str，默认=无默认值，说明：由调用方提供的业务参数。
      - paper_id: str，默认=无默认值，说明：由调用方提供的业务参数。
      - text: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：DocumentChunk
    - 执行步骤：
      1. 表达式执行：'Internal helper for "tests/test_kb_store.py".'
      2. 结果返回：return DocumentChunk(chunkId=chunk_id, paperId=paper_id, title=f'title-{paper_id}', url=f'https://example.org/{paper_id}', doi=None, year=2024, source='external', text=text, order=0)
    """


    return DocumentChunk(
        chunkId=chunk_id,
        paperId=paper_id,
        title=f"title-{paper_id}",
        url=f"https://example.org/{paper_id}",
        doi=None,
        year=2024,
        source="external",
        text=text,
        order=0,
    )


def test_kb_store_upsert_load_and_stats(tmp_path) -> None:
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - tmp_path: Any，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. 变量赋值：store_path <- tmp_path / 'kb' / 'chunks.jsonl'
      3. 变量赋值：store <- KnowledgeBaseStore(str(store_path))
      4. 变量赋值：added <- store.upsert_chunks([_chunk('c-1', 'p-1', 'first chunk text'), _chunk('c-2', 'p-2', 'second chunk text')])
      5. Assert 语句
      6. 变量赋值：added_again <- store.upsert_chunks([_chunk('c-1', 'p-1', 'first chunk text')])
    """


    store_path = tmp_path / "kb" / "chunks.jsonl"
    store = KnowledgeBaseStore(str(store_path))

    added = store.upsert_chunks(
        [
            _chunk("c-1", "p-1", "first chunk text"),
            _chunk("c-2", "p-2", "second chunk text"),
        ]
    )
    assert added == 2

    added_again = store.upsert_chunks([_chunk("c-1", "p-1", "first chunk text")])
    assert added_again == 0

    loaded = store.load_chunks()
    assert len(loaded) == 2
    assert {item.chunkId for item in loaded} == {"c-1", "c-2"}

    loaded_limited = store.load_chunks(limit=1)
    assert len(loaded_limited) == 1

    stats = store.stats()
    assert stats["totalChunks"] == 2
    assert stats["totalPapers"] == 2

