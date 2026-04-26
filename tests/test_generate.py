"""
模块说明：
- 职责：测试模块，通过断言验证业务行为与边界条件。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - test_generate_smoke
"""


from fastapi.testclient import TestClient

from app.main import app


def test_generate_smoke() -> None:
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - 无显式参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. 变量赋值：client <- TestClient(app)
      3. 变量赋值：payload <- {'taskId': 'task-smoke-001', 'topic': '大语言模型在医疗诊断中的应用', 'language': 'zh', 'maxReferences': 10, 'searchDepth': 8}
      4. 变量赋值：response <- client.post('/generate', json=payload)
      5. Assert 语句
      6. Assert 语句
    """


    client = TestClient(app)
    payload = {
        "taskId": "task-smoke-001",
        "topic": "大语言模型在医疗诊断中的应用",
        "language": "zh",
        "maxReferences": 10,
        "searchDepth": 8,
    }

    response = client.post("/generate", json=payload)
    assert response.status_code == 200
    assert "application/json" in response.headers.get("content-type", "")
    assert "charset=utf-8" in response.headers.get("content-type", "").lower()
    body = response.json()
    assert body["taskId"] == payload["taskId"]
    assert body["status"] == "success"
    assert body["referenceCount"] >= 1
    assert "## 参考文献" in body["report"]
    assert body["referenceValidation"]["totalReferences"] == body["referenceCount"]
    assert body["referenceValidation"]["invalidReferenceCount"] == 0
    assert "evidence" in body
    assert isinstance(body["evidence"], list)
    assert len(body["evidence"]) >= 1
    assert "claimEvidenceMap" in body
    assert isinstance(body["claimEvidenceMap"], list)
    assert len(body["claimEvidenceMap"]) >= 1
    assert all(len(item["evidenceIds"]) >= 1 for item in body["claimEvidenceMap"])
    assert all(item["spanStart"] is not None and item["spanEnd"] is not None for item in body["claimEvidenceMap"])
    assert all(item["lineNumber"] is not None for item in body["claimEvidenceMap"])
    assert all(
        body["report"][item["spanStart"] : item["spanEnd"]] == item["claimText"]
        for item in body["claimEvidenceMap"]
    )
    assert "groundingValidation" in body
    assert body["groundingValidation"]["claimsTotal"] == body["groundingValidation"]["groundedClaims"]
    assert body["groundingValidation"]["ungroundedClaims"] == 0
    assert body["groundingValidation"]["groundedRatio"] > 0
    assert "strategyAudit" in body
    assert body["strategyAudit"]["deciderMode"] in {"rule", "qwen", "auto"}
    assert body["strategyAudit"]["retrievalIterations"] >= 1
    assert len(body["strategyAudit"]["retrieval"]) >= 1
    assert len(body["strategyAudit"]["evidence"]) >= 1
    assert all(item["stage"] == "retrieval" for item in body["strategyAudit"]["retrieval"])
    assert all(item["stage"] == "evidence" for item in body["strategyAudit"]["evidence"])
    assert all("action" in item and "reason" in item for item in body["strategyAudit"]["retrieval"])
    assert all("action" in item and "reason" in item for item in body["strategyAudit"]["evidence"])
    assert all("Carbon Neutral" not in item["title"] for item in body["references"])
    assert body["runTrace"]["mode"] == "react-lite"
    assert body["runTrace"]["totalDurationMs"] >= 0
    tools = [step["tool"] for step in body["runTrace"]["steps"]]
    assert "agent_state" in tools
    assert "plan_queries" in tools
    assert "search_literature" in tools
    assert "assess_coverage" in tools
    assert "fetch_content" in tools
    assert "chunk_documents" in tools
    assert "merge_chunks" in tools
    assert "retrieve_evidence" in tools
    assert "hybrid_rank" in tools
    assert "react_decide_evidence_strategy" in tools
    assert "rerank_evidence" in tools
    assert "quality_gate" in tools
    assert "align_outputs_by_claims" in tools
    assert "grounding_hard_gate" in tools
    assert "validate_grounding" in tools
    fetch_steps = [s for s in body["runTrace"]["steps"] if s["tool"] == "fetch_content"]
    assert fetch_steps
    assert all("fulltext=" in (step.get("outputSummary") or "") for step in fetch_steps)
    if "persist_chunks" in tools:
        persist_steps = [s for s in body["runTrace"]["steps"] if s["tool"] == "persist_chunks"]
        assert all(step["status"] == "success" for step in persist_steps)
    if "load_external_chunks" in tools:
        load_steps = [s for s in body["runTrace"]["steps"] if s["tool"] == "load_external_chunks"]
        assert all(step["status"] == "success" for step in load_steps)
    if "embed_chunks" in tools:
        embed_steps = [s for s in body["runTrace"]["steps"] if s["tool"] == "embed_chunks"]
        assert all(step["status"] == "success" for step in embed_steps)
    if "vector_search" in tools:
        vector_steps = [s for s in body["runTrace"]["steps"] if s["tool"] == "vector_search"]
        assert all(step["status"] == "success" for step in vector_steps)
        assert all("queryCount=" in (step.get("inputSummary") or "") for step in vector_steps)
    # Decider step is optional when coverage is already sufficient in the first loop.
    if "react_decide_next_step" in tools:
        decider_steps = [s for s in body["runTrace"]["steps"] if s["tool"] == "react_decide_next_step"]
        assert all(step["status"] == "success" for step in decider_steps)
    assert "write_report" in tools
    used_evidence_ids = {
        evidence_id
        for item in body["claimEvidenceMap"]
        for evidence_id in item["evidenceIds"]
    }
    used_titles = {
        item["title"]
        for item in body["evidence"]
        if item["chunkId"] in used_evidence_ids
    }
    reference_titles = {item["title"] for item in body["references"]}
    assert reference_titles == used_titles
    assert all(step["status"] == "success" for step in body["runTrace"]["steps"])
    assert all("state" in step for step in body["runTrace"]["steps"])
    assert all(isinstance(step["state"], dict) for step in body["runTrace"]["steps"])
