"""
模块说明：
- 职责：测试模块，通过断言验证业务行为与边界条件。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - isolate_test_env
"""


import os

import pytest

from app.core.config import get_settings

os.environ.setdefault("VECTOR_RETRIEVAL_ENABLED", "false")
os.environ.setdefault("RETRIEVAL_MODE", "lexical")
os.environ.setdefault("SEARCH_MODE", "mock")
os.environ.setdefault("SEARCH_FALLBACK_TO_MOCK", "true")
get_settings.cache_clear()


@pytest.fixture(autouse=True)
def isolate_test_env(monkeypatch: pytest.MonkeyPatch):
    """
    函数说明：
    - 作用：业务处理函数，完成一个明确的子任务。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - monkeypatch: pytest.MonkeyPatch，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：未显式标注（通常为 Any 或 None）
    - 执行步骤：
      1. 表达式执行：'Business function "isolate_test_env".'
      2. 表达式执行：monkeypatch.setenv('VECTOR_RETRIEVAL_ENABLED', 'false')
      3. 表达式执行：monkeypatch.setenv('RETRIEVAL_MODE', 'lexical')
      4. 表达式执行：monkeypatch.setenv('SEARCH_MODE', 'mock')
      5. 表达式执行：monkeypatch.setenv('SEARCH_FALLBACK_TO_MOCK', 'true')
      6. 表达式执行：get_settings.cache_clear()
    """


    monkeypatch.setenv("VECTOR_RETRIEVAL_ENABLED", "false")
    monkeypatch.setenv("RETRIEVAL_MODE", "lexical")
    monkeypatch.setenv("SEARCH_MODE", "mock")
    monkeypatch.setenv("SEARCH_FALLBACK_TO_MOCK", "true")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
