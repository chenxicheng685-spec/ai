"""
模块说明：
- 职责：记忆模块，负责历史上下文写入、检索与命名空间隔离。
- 数据结构：
  - MemoryRecord (继承 BaseModel)，字段示例：memoryId: str, namespace: str, topic: str, language: str
  - MemoryStore，以方法行为为主。
- 参数注入：通过 Pydantic `Field` 注入字段约束与默认值。
- 主要入口：
  - MemoryRecord
  - MemoryStore
"""


from __future__ import annotations

import json
from pathlib import Path
from threading import Lock

from pydantic import BaseModel, Field


class MemoryRecord(BaseModel):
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
      - referenceTitles: list[str]
      - evidenceCount: int
    - 参数注入：实例化参数由调用方构造并传入。
    """


    memoryId: str
    namespace: str = "global"
    topic: str
    language: str = "zh"
    summary: str
    queryHints: list[str] = Field(default_factory=list)
    referenceTitles: list[str] = Field(default_factory=list)
    evidenceCount: int = 0
    groundedRatio: float = 0.0
    createdAt: str


class MemoryStore:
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
          1. 表达式执行：'Internal helper for "app/memory/store.py".'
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
          1. 表达式执行：'Internal helper for "app/memory/store.py".'
          2. 表达式执行：self.path.parent.mkdir(parents=True, exist_ok=True)
        """


        self.path.parent.mkdir(parents=True, exist_ok=True)

    def append_records(self, records: list[MemoryRecord]) -> int:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - records: list[MemoryRecord]，默认=无默认值，说明：由调用方提供的业务参数。
        - 输出数据结构：int
        - 执行步骤：
          1. 表达式执行：'Method "append_records" of class "MemoryStore".'
          2. 条件判断：if not records
          3. 上下文管理：with 资源上下文执行
        """


        if not records:
            return 0
        with self._lock:
            self._ensure_parent_dir()
            existing_ids = {record.memoryId for record in self.load_records(limit=None)}
            written = 0
            with self.path.open("a", encoding="utf-8") as handle:
                for record in records:
                    if record.memoryId in existing_ids:
                        continue
                    handle.write(json.dumps(record.model_dump(), ensure_ascii=False) + "\n")
                    existing_ids.add(record.memoryId)
                    written += 1
            return written

    def load_records(
        self,
        *,
        limit: int | None = None,
        namespace: str | None = None,
    ) -> list[MemoryRecord]:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - limit: int | None，默认=无默认值，说明：数量上限控制参数。
          - namespace: str | None，默认=无默认值，说明：命名空间标识，用于隔离记忆或索引数据。
        - 输出数据结构：list[MemoryRecord]
        - 执行步骤：
          1. 表达式执行：'Method "load_records" of class "MemoryStore".'
          2. 条件判断：if not self.path.exists()
          3. AnnAssign 语句
          4. 上下文管理：with 资源上下文执行
          5. 条件判断：if limit is None
          6. 变量赋值：capped <- max(1, limit)
        """


        if not self.path.exists():
            return []
        records: list[MemoryRecord] = []
        with self.path.open("r", encoding="utf-8") as handle:
            for line in handle:
                raw = line.strip()
                if not raw:
                    continue
                try:
                    payload = json.loads(raw)
                    record = MemoryRecord.model_validate(payload)
                except Exception:
                    continue
                if namespace and record.namespace != namespace:
                    continue
                records.append(record)
        if limit is None:
            return records
        capped = max(1, limit)
        if len(records) <= capped:
            return records
        return records[-capped:]

    def stats(self, namespace: str | None = None) -> dict[str, int]:
        """
        函数说明：
        - 作用：业务处理函数，完成一个明确的子任务。
        - 参数注入：
          - 参数由调用方在函数调用时显式传入。
        - 输入数据结构：
          - self: Any，默认=无默认值，说明：类实例本身，由 Python 运行时自动传入。
          - namespace: str | None，默认=None，说明：命名空间标识，用于隔离记忆或索引数据。
        - 输出数据结构：dict[str, int]
        - 执行步骤：
          1. 表达式执行：'Method "stats" of class "MemoryStore".'
          2. 变量赋值：records <- self.load_records(limit=None, namespace=namespace)
          3. 结果返回：return {'totalMemories': len(records), 'totalTopics': len({record.topic for record in records}), 'totalNamespaces': len({record.namespace for record in records})}
        """


        records = self.load_records(limit=None, namespace=namespace)
        return {
            "totalMemories": len(records),
            "totalTopics": len({record.topic for record in records}),
            "totalNamespaces": len({record.namespace for record in records}),
        }
