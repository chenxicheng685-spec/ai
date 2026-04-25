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
    monkeypatch.setenv("VECTOR_RETRIEVAL_ENABLED", "false")
    monkeypatch.setenv("RETRIEVAL_MODE", "lexical")
    monkeypatch.setenv("SEARCH_MODE", "mock")
    monkeypatch.setenv("SEARCH_FALLBACK_TO_MOCK", "true")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
