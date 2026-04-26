"""
模块说明：
- 职责：测试模块，通过断言验证业务行为与边界条件。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - test_mcp_tools_and_call_validate
  - test_mcp_call_unknown_tool
  - test_mcp_resources_list_and_read
  - test_mcp_rpc_success_and_method_error
  - test_mcp_call_agent_generate_report
"""


from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.routes_mcp import router
from app.schemas.generate import GenerateResponse


def test_mcp_tools_and_call_validate() -> None:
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
      2. 变量赋值：app <- FastAPI()
      3. 表达式执行：app.include_router(router)
      4. 变量赋值：client <- TestClient(app)
      5. 变量赋值：tools_response <- client.get('/mcp/tools')
      6. Assert 语句
    """


    app = FastAPI()
    app.include_router(router)
    client = TestClient(app)

    tools_response = client.get("/mcp/tools")
    assert tools_response.status_code == 200
    tools_body = tools_response.json()
    assert tools_body["status"] == "success"
    names = {item["name"] for item in tools_body["tools"]}
    assert "retrieve.search_literature" in names
    assert "fetch.reference_content" in names
    assert "compose.write_report" in names
    assert "validate.references" in names
    assert "agent.generate_report" in names

    call_response = client.post(
        "/mcp/call",
        json={
            "tool": "validate.references",
            "arguments": {
                "references": [
                    {
                        "title": "Paper A",
                        "url": "https://example.org/paper-a",
                        "doi": None,
                        "year": 2024,
                        "source": "mock",
                    }
                ]
            },
        },
    )
    assert call_response.status_code == 200
    call_body = call_response.json()
    assert call_body["status"] == "success"
    assert call_body["tool"] == "validate.references"
    assert call_body["result"]["totalReferences"] == 1
    assert call_body["result"]["validUrlCount"] == 1


def test_mcp_call_unknown_tool() -> None:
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
      2. 变量赋值：app <- FastAPI()
      3. 表达式执行：app.include_router(router)
      4. 变量赋值：client <- TestClient(app)
      5. 变量赋值：response <- client.post('/mcp/call', json={'tool': 'missing.skill', 'arguments': {}})
      6. Assert 语句
    """


    app = FastAPI()
    app.include_router(router)
    client = TestClient(app)

    response = client.post("/mcp/call", json={"tool": "missing.skill", "arguments": {}})
    assert response.status_code == 404


def test_mcp_resources_list_and_read() -> None:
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
      2. 变量赋值：app <- FastAPI()
      3. 表达式执行：app.include_router(router)
      4. 变量赋值：client <- TestClient(app)
      5. 变量赋值：list_response <- client.get('/mcp/resources')
      6. Assert 语句
    """


    app = FastAPI()
    app.include_router(router)
    client = TestClient(app)

    list_response = client.get("/mcp/resources")
    assert list_response.status_code == 200
    list_body = list_response.json()
    assert list_body["status"] == "success"

    uris = {item["uri"] for item in list_body["resources"]}
    assert "resource://skills/catalog" in uris
    assert "resource://kb/stats" in uris
    assert "resource://tools/metrics" in uris
    assert "resource://memory/stats" in uris
    assert "resource://agent/capabilities" in uris

    read_response = client.post(
        "/mcp/resources/read",
        json={"uri": "resource://skills/catalog"},
    )
    assert read_response.status_code == 200
    read_body = read_response.json()
    assert read_body["status"] == "success"
    assert read_body["uri"] == "resource://skills/catalog"
    assert "skills" in read_body["content"]
    assert isinstance(read_body["content"]["skills"], list)


def test_mcp_rpc_success_and_method_error() -> None:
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
      2. 变量赋值：app <- FastAPI()
      3. 表达式执行：app.include_router(router)
      4. 变量赋值：client <- TestClient(app)
      5. 变量赋值：list_response <- client.post('/mcp/rpc', json={'jsonrpc': '2.0', 'id': 1, 'method': 'tools/list', 'params': {}})
      6. Assert 语句
    """


    app = FastAPI()
    app.include_router(router)
    client = TestClient(app)

    list_response = client.post(
        "/mcp/rpc",
        json={"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}},
    )
    assert list_response.status_code == 200
    list_body = list_response.json()
    assert list_body["jsonrpc"] == "2.0"
    assert list_body["id"] == 1
    assert list_body["error"] is None
    assert "tools" in list_body["result"]
    assert len(list_body["result"]["tools"]) >= 1

    call_response = client.post(
        "/mcp/rpc",
        json={
            "jsonrpc": "2.0",
            "id": "validate-1",
            "method": "tools/call",
            "params": {
                "tool": "validate.references",
                "arguments": {
                    "references": [
                        {
                            "title": "Paper A",
                            "url": "https://example.org/paper-a",
                            "doi": None,
                            "year": 2024,
                            "source": "mock",
                        }
                    ]
                },
            },
        },
    )
    assert call_response.status_code == 200
    call_body = call_response.json()
    assert call_body["id"] == "validate-1"
    assert call_body["error"] is None
    assert call_body["result"]["tool"] == "validate.references"
    assert call_body["result"]["result"]["totalReferences"] == 1

    bad_method = client.post(
        "/mcp/rpc",
        json={"jsonrpc": "2.0", "id": 2, "method": "skills/run", "params": {}},
    )
    assert bad_method.status_code == 200
    bad_method_body = bad_method.json()
    assert bad_method_body["result"] is None
    assert bad_method_body["error"]["code"] == -32601


def test_mcp_call_agent_generate_report(monkeypatch) -> None:
    """
    函数说明：
    - 作用：测试用例函数，用于断言目标行为是否符合预期。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - monkeypatch: Any，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Test case entrypoint for behavior verification.'
      2. 变量赋值：app <- FastAPI()
      3. 表达式执行：app.include_router(router)
      4. 变量赋值：client <- TestClient(app)
      5. FunctionDef 语句
      6. 表达式执行：monkeypatch.setattr('app.api.routes_mcp.orchestrator.run', _fake_run)
    """


    app = FastAPI()
    app.include_router(router)
    client = TestClient(app)

    def _fake_run(payload):
        return GenerateResponse(
            taskId=payload.taskId,
            status="success",
            report="# Mock Report",
            references=[],
            referenceCount=0,
            tokenUsage=0,
            message=None,
            referenceValidation=None,
            evidence=[],
            claimEvidenceMap=[],
            groundingValidation=None,
            runTrace=None,
        )

    monkeypatch.setattr("app.api.routes_mcp.orchestrator.run", _fake_run)

    response = client.post(
        "/mcp/call",
        json={
            "tool": "agent.generate_report",
            "arguments": {
                "taskId": "task-mcp-agent-001",
                "topic": "大语言模型在医疗诊断中的应用",
                "language": "zh",
                "maxReferences": 8,
                "searchDepth": 5,
                "useExternalKnowledge": True,
            },
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "success"
    assert body["tool"] == "agent.generate_report"
    assert body["result"]["taskId"] == "task-mcp-agent-001"
    assert body["result"]["status"] == "success"
    assert body["result"]["report"] == "# Mock Report"
