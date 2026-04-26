# -*- coding: utf-8 -*-
"""
模块说明：
- 职责：脚本模块，用于自动化执行、文档生成或 CI 辅助任务。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - _chapter_for_path
  - _read_source
  - _annotation_to_str
  - _expr_to_str
  - _truncate_text
  - _extract_target_names
  - _collect_local_vars
  - _stmt_to_step
"""


from __future__ import annotations

import ast
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "docs" / "python_zero_manual"

MAX_SNIPPET_LINES = 70
HEAD_SNIPPET_LINES = 45
TAIL_SNIPPET_LINES = 20
MAX_CALLS_SHOWN = 14
MAX_EXPR_LEN = 140

CHAPTERS = {
    "1": {
        "file_name": "chapter_01_entry_and_bus.md",
        "title": "项目入口与总线",
        "prefixes": ("app/main.py", "app/__init__.py"),
        "goal": "理解服务从哪里启动、路由如何挂载。",
    },
    "2": {
        "file_name": "chapter_02_core_config_response.md",
        "title": "配置与响应层",
        "prefixes": ("app/core/",),
        "goal": "理解配置加载、编码响应与全局参数传递。",
    },
    "3": {
        "file_name": "chapter_03_schema_contracts.md",
        "title": "Schema（接口契约）",
        "prefixes": ("app/schemas/",),
        "goal": "理解请求/响应字段是如何定义和校验的。",
    },
    "4": {
        "file_name": "chapter_04_api_routes.md",
        "title": "API 路由层",
        "prefixes": ("app/api/",),
        "goal": "理解每个 HTTP 路由如何连接到业务模块。",
    },
    "5": {
        "file_name": "chapter_05_orchestrator.md",
        "title": "Orchestrator（单 Agent 主流程）",
        "prefixes": ("app/orchestrator/",),
        "goal": "理解单 Agent 的完整编排流程与状态流转。",
    },
    "6": {
        "file_name": "chapter_06_tools.md",
        "title": "Tool 层",
        "prefixes": ("app/tools/",),
        "goal": "理解工具的注册、执行、契约与真实业务逻辑。",
    },
    "7": {
        "file_name": "chapter_07_services.md",
        "title": "Service 层",
        "prefixes": ("app/services/",),
        "goal": "理解质量门禁、校验和重排等核心策略函数。",
    },
    "8": {
        "file_name": "chapter_08_rag.md",
        "title": "RAG 层",
        "prefixes": ("app/rag/",),
        "goal": "理解分块、检索、向量与混排融合的代码实现。",
    },
    "9": {
        "file_name": "chapter_09_skills.md",
        "title": "Skill 层",
        "prefixes": ("app/skills/",),
        "goal": "理解能力封装与复用机制。",
    },
    "10": {
        "file_name": "chapter_10_mcp.md",
        "title": "MCP 层",
        "prefixes": ("app/mcp/",),
        "goal": "理解 MCP 适配器如何暴露 tools/resources/rpc。",
    },
    "11": {
        "file_name": "chapter_11_memory.md",
        "title": "Memory 层",
        "prefixes": ("app/memory/",),
        "goal": "理解记忆写入、召回、打分与统计。",
    },
    "12": {
        "file_name": "chapter_12_eval.md",
        "title": "Eval 层",
        "prefixes": ("app/eval/",),
        "goal": "理解回归评测和检索评测的具体指标计算实现。",
    },
    "13": {
        "file_name": "chapter_13_data.md",
        "title": "Data 模块",
        "prefixes": ("app/data/",),
        "goal": "理解离线 mock 数据如何为开发和测试提供支撑。",
    },
    "14": {
        "file_name": "chapter_14_tests.md",
        "title": "Tests（测试与验收）",
        "prefixes": ("tests/",),
        "goal": "用测试函数反向理解系统行为与预期。",
    },
}


FILE_PURPOSE_HINTS = {
    "app/main.py": "FastAPI 启动入口，负责统一注册路由和响应类。",
    "app/orchestrator/pipeline.py": "全系统主编排器，是最关键的业务执行文件。",
    "app/tools/registry.py": "工具注册执行框架，承担 trace 和 metrics。",
    "app/mcp/adapter.py": "MCP 风格适配器，实现 tools/resources/rpc 的统一访问。",
    "app/skills/factory.py": "默认技能工厂，定义可复用能力集合。",
    "app/memory/manager.py": "记忆策略层，负责 recall 与 write 逻辑。",
    "app/eval/regression_suite.py": "生成质量回归评测实现。",
    "app/eval/retrieval_eval_suite.py": "检索质量评测实现（Recall@K/MRR/nDCG）。",
}

PARAM_HINTS = {
    "self": "类实例本身，Python 面向对象方法默认第一个参数。",
    "cls": "类对象本身，类方法默认第一个参数。",
    "topic": "用户输入的研究主题，是检索与写作主线。",
    "language": "语言参数（通常是 `zh` 或 `en`）。",
    "query": "单条检索查询语句。",
    "queries": "多条检索查询集合。",
    "payload": "请求体对象，通常由 API 层传入。",
    "candidates": "候选文献集合，通常来自检索结果。",
    "ranked": "排序后的文献集合。",
    "summaries": "结构化摘要集合。",
    "evidence": "证据块集合（RAG 召回结果）。",
    "references": "引用列表。",
    "chunks": "文档分块结果。",
    "documents": "抓取后的文档对象列表。",
    "namespace": "命名空间，用于区分不同记忆域。",
    "limit": "数量上限参数。",
    "iteration": "当前迭代轮次。",
    "max_iterations": "最大迭代次数。",
    "kwargs": "可变关键字参数集合。",
}


def _chapter_for_path(rel_path: str) -> str | None:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - rel_path: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：str | None
    - 执行步骤：
      1. 表达式执行：'Internal helper for "scripts/regenerate_zero_manual.py".'
      2. 循环处理：for (chapter_id, conf) in CHAPTERS.items()
      3. 结果返回：return None
    """


    for chapter_id, conf in CHAPTERS.items():
        for prefix in conf["prefixes"]:
            if rel_path == prefix or rel_path.startswith(prefix):
                return chapter_id
    return None


def _read_source(path: Path) -> str:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - path: Path，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：str
    - 执行步骤：
      1. 表达式执行：'Internal helper for "scripts/regenerate_zero_manual.py".'
      2. 结果返回：return path.read_text(encoding='utf-8', errors='ignore').lstrip('\ufeff')
    """


    return path.read_text(encoding="utf-8", errors="ignore").lstrip("\ufeff")


def _annotation_to_str(node: ast.AST | None) -> str:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - node: ast.AST | None，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：str
    - 执行步骤：
      1. 表达式执行：'Internal helper for "scripts/regenerate_zero_manual.py".'
      2. 条件判断：if node is None
      3. 异常处理：try/except 分支控制
    """


    if node is None:
        return ""
    try:
        return ast.unparse(node)
    except Exception:
        return ""


def _expr_to_str(node: ast.AST | None) -> str:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - node: ast.AST | None，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：str
    - 执行步骤：
      1. 表达式执行：'Internal helper for "scripts/regenerate_zero_manual.py".'
      2. 条件判断：if node is None
      3. 异常处理：try/except 分支控制
    """


    if node is None:
        return ""
    try:
        return ast.unparse(node)
    except Exception:
        return ""


def _truncate_text(text: str, limit: int = MAX_EXPR_LEN) -> str:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - text: str，默认=无默认值，说明：由调用方提供的业务参数。
      - limit: int，默认=MAX_EXPR_LEN，说明：数量上限控制参数。
    - 输出数据结构：str
    - 执行步骤：
      1. 表达式执行：'Internal helper for "scripts/regenerate_zero_manual.py".'
      2. 变量赋值：compact <- ' '.join((text or '').split())
      3. 条件判断：if len(compact) <= limit
      4. 结果返回：return compact[:limit - 3] + '...'
    """


    compact = " ".join((text or "").split())
    if len(compact) <= limit:
        return compact
    return compact[: limit - 3] + "..."


def _extract_target_names(target: ast.AST) -> list[str]:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - target: ast.AST，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：list[str]
    - 执行步骤：
      1. 表达式执行：'Internal helper for "scripts/regenerate_zero_manual.py".'
      2. AnnAssign 语句
      3. 条件判断：if isinstance(target, ast.Name)
      4. 结果返回：return names
    """


    names: list[str] = []
    if isinstance(target, ast.Name):
        names.append(target.id)
    elif isinstance(target, (ast.Tuple, ast.List)):
        for elt in target.elts:
            names.extend(_extract_target_names(elt))
    elif isinstance(target, ast.Attribute):
        names.append(_expr_to_str(target) or "attr")
    return names


def _collect_local_vars(node: ast.FunctionDef | ast.AsyncFunctionDef) -> list[str]:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - node: ast.FunctionDef | ast.AsyncFunctionDef，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：list[str]
    - 执行步骤：
      1. 表达式执行：'Internal helper for "scripts/regenerate_zero_manual.py".'
      2. AnnAssign 语句
      3. 循环处理：for child in ast.walk(node)
      4. 结果返回：return sorted(names)
    """


    names: set[str] = set()
    for child in ast.walk(node):
        if isinstance(child, ast.Assign):
            for t in child.targets:
                for name in _extract_target_names(t):
                    if name and not name.startswith("self."):
                        names.add(name)
        elif isinstance(child, ast.AnnAssign):
            for name in _extract_target_names(child.target):
                if name and not name.startswith("self."):
                    names.add(name)
        elif isinstance(child, ast.AugAssign):
            for name in _extract_target_names(child.target):
                if name and not name.startswith("self."):
                    names.add(name)
        elif isinstance(child, (ast.For, ast.AsyncFor)):
            for name in _extract_target_names(child.target):
                if name and not name.startswith("self."):
                    names.add(name)
        elif isinstance(child, ast.With):
            for item in child.items:
                if item.optional_vars is not None:
                    for name in _extract_target_names(item.optional_vars):
                        if name and not name.startswith("self."):
                            names.add(name)
    return sorted(names)


def _stmt_to_step(stmt: ast.stmt, idx: int) -> str:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - stmt: ast.stmt，默认=无默认值，说明：由调用方提供的业务参数。
      - idx: int，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：str
    - 执行步骤：
      1. 表达式执行：'Internal helper for "scripts/regenerate_zero_manual.py".'
      2. 条件判断：if isinstance(stmt, ast.Assign)
      3. 条件判断：if isinstance(stmt, ast.AnnAssign)
      4. 条件判断：if isinstance(stmt, ast.AugAssign)
      5. 条件判断：if isinstance(stmt, ast.Expr)
      6. 条件判断：if isinstance(stmt, ast.If)
    """


    if isinstance(stmt, ast.Assign):
        targets = ", ".join(_truncate_text(_expr_to_str(t) or "target") for t in stmt.targets)
        value = _truncate_text(_expr_to_str(stmt.value) or "value")
        return f"{idx}. 赋值：`{targets} = {value}`。"
    if isinstance(stmt, ast.AnnAssign):
        target = _truncate_text(_expr_to_str(stmt.target) or "target")
        value = _truncate_text(_expr_to_str(stmt.value) or "None")
        anno = _truncate_text(_expr_to_str(stmt.annotation) or "")
        if anno:
            return f"{idx}. 注解赋值：`{target}: {anno} = {value}`。"
        return f"{idx}. 注解赋值：`{target} = {value}`。"
    if isinstance(stmt, ast.AugAssign):
        target = _truncate_text(_expr_to_str(stmt.target) or "target")
        op = stmt.op.__class__.__name__
        value = _truncate_text(_expr_to_str(stmt.value) or "value")
        return f"{idx}. 累加/更新：`{target} ({op})= {value}`。"
    if isinstance(stmt, ast.Expr):
        expr = _truncate_text(_expr_to_str(stmt.value) or "expr")
        return f"{idx}. 执行表达式：`{expr}`。"
    if isinstance(stmt, ast.If):
        cond = _truncate_text(_expr_to_str(stmt.test) or "condition")
        return (
            f"{idx}. 条件分支：`if {cond}`，真分支 {len(stmt.body)} 条语句，"
            f"假分支 {len(stmt.orelse)} 条语句。"
        )
    if isinstance(stmt, (ast.For, ast.AsyncFor)):
        target = _truncate_text(_expr_to_str(stmt.target) or "item")
        iterator = _truncate_text(_expr_to_str(stmt.iter) or "iterable")
        return f"{idx}. 循环：遍历 `{iterator}`，当前变量为 `{target}`。"
    if isinstance(stmt, ast.While):
        cond = _truncate_text(_expr_to_str(stmt.test) or "condition")
        return f"{idx}. While 循环：条件为 `{cond}`。"
    if isinstance(stmt, ast.Try):
        return (
            f"{idx}. 异常处理：try 语句（except={len(stmt.handlers)}，"
            f"finally={'yes' if bool(stmt.finalbody) else 'no'}）。"
        )
    if isinstance(stmt, ast.With):
        contexts = ", ".join(
            _truncate_text(_expr_to_str(item.context_expr) or "context") for item in stmt.items
        )
        return f"{idx}. 上下文管理：`with {contexts}`。"
    if isinstance(stmt, ast.Return):
        value = _truncate_text(_expr_to_str(stmt.value) or "None")
        return f"{idx}. 返回结果：`return {value}`。"
    if isinstance(stmt, ast.Raise):
        value = _truncate_text(_expr_to_str(stmt.exc) or "Exception")
        return f"{idx}. 抛出异常：`raise {value}`。"
    if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return f"{idx}. 定义内部函数：`{stmt.name}`（延迟到调用时执行）。"
    if isinstance(stmt, ast.ClassDef):
        return f"{idx}. 定义内部类：`{stmt.name}`。"
    if isinstance(stmt, ast.Pass):
        return f"{idx}. 空语句：`pass`。"
    stmt_kind = stmt.__class__.__name__
    return f"{idx}. 执行 `{stmt_kind}` 语句。"


def _build_execution_steps(statements: list[ast.stmt]) -> list[str]:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - statements: list[ast.stmt]，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：list[str]
    - 执行步骤：
      1. 表达式执行：'Internal helper for "scripts/regenerate_zero_manual.py".'
      2. 条件判断：if not statements
      3. 结果返回：return [_stmt_to_step(stmt, idx + 1) for idx, stmt in enumerate(statements)]
    """


    if not statements:
        return ["1. 函数体为空。"]
    return [_stmt_to_step(stmt, idx + 1) for idx, stmt in enumerate(statements)]


def _build_args_meta(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> list[dict]:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - fn: ast.FunctionDef | ast.AsyncFunctionDef，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：list[dict]
    - 执行步骤：
      1. 表达式执行：'Internal helper for "scripts/regenerate_zero_manual.py".'
      2. 变量赋值：args <- fn.args
      3. AnnAssign 语句
      4. 变量赋值：pos_args <- list(args.posonlyargs) + list(args.args)
      5. 变量赋值：pos_defaults <- [None] * (len(pos_args) - len(args.defaults)) + list(args.defaults)
      6. 循环处理：for (idx, arg) in enumerate(pos_args)
    """


    args = fn.args
    result: list[dict] = []

    pos_args = list(args.posonlyargs) + list(args.args)
    pos_defaults = [None] * (len(pos_args) - len(args.defaults)) + list(args.defaults)

    for idx, arg in enumerate(pos_args):
        kind = "posonly" if idx < len(args.posonlyargs) else "arg"
        result.append(
            {
                "name": arg.arg,
                "kind": kind,
                "annotation": _annotation_to_str(arg.annotation),
                "default": _expr_to_str(pos_defaults[idx]),
            }
        )

    if args.vararg is not None:
        result.append(
            {
                "name": args.vararg.arg,
                "kind": "vararg",
                "annotation": _annotation_to_str(args.vararg.annotation),
                "default": "",
            }
        )

    if args.kwonlyargs:
        for kwarg, kwdefault in zip(args.kwonlyargs, args.kw_defaults, strict=False):
            result.append(
                {
                    "name": kwarg.arg,
                    "kind": "kwonly",
                    "annotation": _annotation_to_str(kwarg.annotation),
                    "default": _expr_to_str(kwdefault),
                }
            )

    if args.kwarg is not None:
        result.append(
            {
                "name": args.kwarg.arg,
                "kind": "kwarg",
                "annotation": _annotation_to_str(args.kwarg.annotation),
                "default": "",
            }
        )
    return result


def _signature_from_meta(
    name: str,
    args_meta: list[dict],
    is_async: bool,
    returns: str,
) -> str:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - name: str，默认=无默认值，说明：由调用方提供的业务参数。
      - args_meta: list[dict]，默认=无默认值，说明：由调用方提供的业务参数。
      - is_async: bool，默认=无默认值，说明：由调用方提供的业务参数。
      - returns: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：str
    - 执行步骤：
      1. 表达式执行：'Internal helper for "scripts/regenerate_zero_manual.py".'
      2. AnnAssign 语句
      3. 变量赋值：has_kwonly <- any((item['kind'] == 'kwonly' for item in args_meta))
      4. 变量赋值：has_vararg <- any((item['kind'] == 'vararg' for item in args_meta))
      5. 变量赋值：posonly_count <- sum((1 for item in args_meta if item['kind'] == 'posonly'))
      6. 循环处理：for (idx, item) in enumerate(args_meta)
    """


    parts: list[str] = []
    has_kwonly = any(item["kind"] == "kwonly" for item in args_meta)
    has_vararg = any(item["kind"] == "vararg" for item in args_meta)
    posonly_count = sum(1 for item in args_meta if item["kind"] == "posonly")

    for idx, item in enumerate(args_meta):
        token = item["name"]
        if item["kind"] == "vararg":
            token = "*" + token
        elif item["kind"] == "kwarg":
            token = "**" + token
        if item["annotation"]:
            token += f": {item['annotation']}"
        if item["default"]:
            token += f" = {item['default']}"
        parts.append(token)
        if posonly_count and idx + 1 == posonly_count:
            parts.append("/")

    if has_kwonly and not has_vararg:
        insert_at = posonly_count + sum(1 for item in args_meta if item["kind"] == "arg")
        if insert_at <= len(parts):
            parts.insert(insert_at, "*")

    prefix = "async def" if is_async else "def"
    ret = f" -> {returns}" if returns else ""
    return f"{prefix} {name}({', '.join(parts)}){ret}"


def _collect_calls(node: ast.AST) -> list[str]:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - node: ast.AST，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：list[str]
    - 执行步骤：
      1. 表达式执行：'Internal helper for "scripts/regenerate_zero_manual.py".'
      2. AnnAssign 语句
      3. 循环处理：for child in ast.walk(node)
      4. 结果返回：return sorted(names)
    """


    names: set[str] = set()
    for child in ast.walk(node):
        if isinstance(child, ast.Call):
            fn = child.func
            if isinstance(fn, ast.Name):
                names.add(fn.id)
            elif isinstance(fn, ast.Attribute):
                names.add(fn.attr)
    return sorted(names)


def _collect_raises(node: ast.AST) -> list[str]:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - node: ast.AST，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：list[str]
    - 执行步骤：
      1. 表达式执行：'Internal helper for "scripts/regenerate_zero_manual.py".'
      2. AnnAssign 语句
      3. 循环处理：for child in ast.walk(node)
      4. 结果返回：return sorted(names)
    """


    names: set[str] = set()
    for child in ast.walk(node):
        if isinstance(child, ast.Raise) and child.exc is not None:
            exc = child.exc
            if isinstance(exc, ast.Call):
                if isinstance(exc.func, ast.Name):
                    names.add(exc.func.id)
                elif isinstance(exc.func, ast.Attribute):
                    names.add(exc.func.attr)
            elif isinstance(exc, ast.Name):
                names.add(exc.id)
    return sorted(names)


def _control_stats(node: ast.AST) -> dict:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - node: ast.AST，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：dict
    - 执行步骤：
      1. 表达式执行：'Internal helper for "scripts/regenerate_zero_manual.py".'
      2. 结果返回：return {'if': sum((isinstance(child, ast.If) for child in ast.walk(node))), 'for': sum((isinstance(child, (ast.For, ast.AsyncFor)) for child in ast.walk(node))), 'while': sum((isinstance(child, ast.While) for child in ast.walk(node))), 'try': sum((isinstance(child, ast.Try) for child in ast.walk(node))), 'return': sum((isinstance(child, ast.Return) for child in ast.walk(node)))}
    """


    return {
        "if": sum(isinstance(child, ast.If) for child in ast.walk(node)),
        "for": sum(isinstance(child, (ast.For, ast.AsyncFor)) for child in ast.walk(node)),
        "while": sum(isinstance(child, ast.While) for child in ast.walk(node)),
        "try": sum(isinstance(child, ast.Try) for child in ast.walk(node)),
        "return": sum(isinstance(child, ast.Return) for child in ast.walk(node)),
    }


def _return_summary(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - node: ast.FunctionDef | ast.AsyncFunctionDef，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：str
    - 执行步骤：
      1. 表达式执行：'Internal helper for "scripts/regenerate_zero_manual.py".'
      2. 变量赋值：ret_annotation <- _annotation_to_str(node.returns)
      3. 条件判断：if ret_annotation
      4. 变量赋值：has_return_value <- any((isinstance(child, ast.Return) and child.value is not None for child in ast.walk(node)))
      5. 条件判断：if has_return_value
      6. 结果返回：return '函数无显式返回值（默认返回 `None`）。'
    """


    ret_annotation = _annotation_to_str(node.returns)
    if ret_annotation:
        return f"函数声明返回类型：`{ret_annotation}`。"
    has_return_value = any(
        isinstance(child, ast.Return) and child.value is not None for child in ast.walk(node)
    )
    if has_return_value:
        return "函数存在显式 `return <value>`，会返回业务数据。"
    return "函数无显式返回值（默认返回 `None`）。"


def _snippet_from_lines(lines: list[str], start: int, end: int) -> str:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - lines: list[str]，默认=无默认值，说明：由调用方提供的业务参数。
      - start: int，默认=无默认值，说明：由调用方提供的业务参数。
      - end: int，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：str
    - 执行步骤：
      1. 表达式执行：'Internal helper for "scripts/regenerate_zero_manual.py".'
      2. 变量赋值：block <- lines[start - 1:end]
      3. 条件判断：if len(block) <= MAX_SNIPPET_LINES
      4. 变量赋值：head <- block[:HEAD_SNIPPET_LINES]
      5. 变量赋值：tail <- block[-TAIL_SNIPPET_LINES:]
      6. 变量赋值：omitted <- len(block) - len(head) - len(tail)
    """


    block = lines[start - 1 : end]
    if len(block) <= MAX_SNIPPET_LINES:
        return "\n".join(block)
    head = block[:HEAD_SNIPPET_LINES]
    tail = block[-TAIL_SNIPPET_LINES:]
    omitted = len(block) - len(head) - len(tail)
    return "\n".join(head + [f"... # 省略 {omitted} 行 ..."] + tail)


def _callable_to_info(
    node: ast.FunctionDef | ast.AsyncFunctionDef,
    rel_path: str,
    lines: list[str],
) -> dict:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - node: ast.FunctionDef | ast.AsyncFunctionDef，默认=无默认值，说明：由调用方提供的业务参数。
      - rel_path: str，默认=无默认值，说明：由调用方提供的业务参数。
      - lines: list[str]，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：dict
    - 执行步骤：
      1. 表达式执行：'Internal helper for "scripts/regenerate_zero_manual.py".'
      2. 变量赋值：args_meta <- _build_args_meta(node)
      3. 结果返回：return {'name': node.name, 'is_async': isinstance(node, ast.AsyncFunctionDef), 'line': int(getattr(node, 'lineno', 0) or 0), 'end_line': int(getattr(node, 'end_lineno', getattr(node, 'lineno', 0)) or 0), 'docstring': ast.get_docstring(node) or '', 'args': args_meta, 'signature': _signature_from_meta(name=node.name, args_meta=args_meta, is_async=isinstance(node, ast.AsyncFunctionDef), returns=_annotation_to_str(node.returns)), 'calls': _collect_calls(node), 'raises': _collect_raises(node), 'stats': _control_stats(node), 'return_summary': _return_summary(node), 'local_vars': _collect_local_vars(node), 'steps': _build_execution_steps(node.body), 'snippet': _snippet_from_lines(lines, int(getattr(node, 'lineno', 1) or 1), int(getattr(node, 'end_lineno', getattr(node, 'lineno', 1)) or 1)), 'path': rel_path}
    """


    args_meta = _build_args_meta(node)
    return {
        "name": node.name,
        "is_async": isinstance(node, ast.AsyncFunctionDef),
        "line": int(getattr(node, "lineno", 0) or 0),
        "end_line": int(getattr(node, "end_lineno", getattr(node, "lineno", 0)) or 0),
        "docstring": ast.get_docstring(node) or "",
        "args": args_meta,
        "signature": _signature_from_meta(
            name=node.name,
            args_meta=args_meta,
            is_async=isinstance(node, ast.AsyncFunctionDef),
            returns=_annotation_to_str(node.returns),
        ),
        "calls": _collect_calls(node),
        "raises": _collect_raises(node),
        "stats": _control_stats(node),
        "return_summary": _return_summary(node),
        "local_vars": _collect_local_vars(node),
        "steps": _build_execution_steps(node.body),
        "snippet": _snippet_from_lines(
            lines,
            int(getattr(node, "lineno", 1) or 1),
            int(getattr(node, "end_lineno", getattr(node, "lineno", 1)) or 1),
        ),
        "path": rel_path,
    }


def _imports_of_module(tree: ast.Module) -> list[str]:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - tree: ast.Module，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：list[str]
    - 执行步骤：
      1. 表达式执行：'Internal helper for "scripts/regenerate_zero_manual.py".'
      2. AnnAssign 语句
      3. 循环处理：for node in tree.body
      4. 结果返回：return items
    """


    items: list[str] = []
    for node in tree.body:
        if isinstance(node, ast.Import):
            for alias in node.names:
                items.append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            names = ", ".join(alias.name for alias in node.names)
            items.append(f"{module} -> {names}")
    return items


def _parse_file(path: Path, rel_path: str) -> dict:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - path: Path，默认=无默认值，说明：由调用方提供的业务参数。
      - rel_path: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：dict
    - 执行步骤：
      1. 表达式执行：'Internal helper for "scripts/regenerate_zero_manual.py".'
      2. 变量赋值：source <- _read_source(path)
      3. 变量赋值：lines <- source.splitlines()
      4. 异常处理：try/except 分支控制
      5. AnnAssign 语句
      6. AnnAssign 语句
    """


    source = _read_source(path)
    lines = source.splitlines()
    try:
        tree = ast.parse(source)
    except Exception as exc:  # pragma: no cover
        return {
            "path": rel_path,
            "parse_error": str(exc),
            "imports": [],
            "functions": [],
            "classes": [],
        }

    functions: list[dict] = []
    classes: list[dict] = []
    module_statements: list[ast.stmt] = []

    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            functions.append(_callable_to_info(node, rel_path, lines))
        elif isinstance(node, ast.ClassDef):
            class_info = {
                "name": node.name,
                "line": int(getattr(node, "lineno", 0) or 0),
                "docstring": ast.get_docstring(node) or "",
                "methods": [],
            }
            for child in node.body:
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    class_info["methods"].append(_callable_to_info(child, rel_path, lines))
            classes.append(class_info)
        elif not isinstance(node, (ast.Import, ast.ImportFrom)):
            module_statements.append(node)

    return {
        "path": rel_path,
        "parse_error": "",
        "imports": _imports_of_module(tree),
        "functions": functions,
        "classes": classes,
        "module_steps": _build_execution_steps(module_statements),
        "module_has_runtime_code": bool(module_statements),
        "module_snippet": _snippet_from_lines(lines, 1, len(lines)) if lines else "",
    }


def _iter_project_python_files() -> list[Path]:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - 无显式参数。
    - 输出数据结构：list[Path]
    - 执行步骤：
      1. 表达式执行：'Internal helper for "scripts/regenerate_zero_manual.py".'
      2. AnnAssign 语句
      3. 循环处理：for path in ROOT.rglob('*.py')
      4. 结果返回：return sorted(files)
    """


    files: list[Path] = []
    for path in ROOT.rglob("*.py"):
        if any(part.startswith(".venv") for part in path.parts):
            continue
        if "__pycache__" in path.parts:
            continue
        rel = path.relative_to(ROOT).as_posix()
        if rel.startswith("app/") or rel.startswith("tests/"):
            files.append(path)
    return sorted(files)


def _file_purpose(path: str) -> str:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - path: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：str
    - 执行步骤：
      1. 表达式执行：'Internal helper for "scripts/regenerate_zero_manual.py".'
      2. 条件判断：if path in FILE_PURPOSE_HINTS
      3. 条件判断：if path.endswith('__init__.py')
      4. 条件判断：if path.startswith('tests/')
      5. 结果返回：return '业务模块文件，建议结合同目录文件一起阅读。'
    """


    if path in FILE_PURPOSE_HINTS:
        return FILE_PURPOSE_HINTS[path]
    if path.endswith("__init__.py"):
        return "包初始化文件，主要用于声明模块与导出符号。"
    if path.startswith("tests/"):
        return "测试文件，验证对应业务模块在正常路径和边界路径下的行为。"
    return "业务模块文件，建议结合同目录文件一起阅读。"


def _param_desc(param_name: str) -> str:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - param_name: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：str
    - 执行步骤：
      1. 表达式执行：'Internal helper for "scripts/regenerate_zero_manual.py".'
      2. 结果返回：return PARAM_HINTS.get(param_name, '普通参数，具体语义请结合调用上下文理解。')
    """


    return PARAM_HINTS.get(param_name, "普通参数，具体语义请结合调用上下文理解。")


def _callable_purpose(name: str, is_test_file: bool) -> str:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - name: str，默认=无默认值，说明：由调用方提供的业务参数。
      - is_test_file: bool，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：str
    - 执行步骤：
      1. 表达式执行：'Internal helper for "scripts/regenerate_zero_manual.py".'
      2. 条件判断：if name.startswith('test_')
      3. 条件判断：if is_test_file and name.startswith('_')
      4. 条件判断：if name.startswith('_')
      5. 条件判断：if name.startswith('get_')
      6. 条件判断：if name.startswith('build_') or name.startswith('_build_')
    """


    if name.startswith("test_"):
        return "测试用例入口：用于断言某个行为满足预期。"
    if is_test_file and name.startswith("_"):
        return "测试辅助函数：为多个测试用例复用构造逻辑。"
    if name.startswith("_"):
        return "内部辅助函数：通常被同文件核心函数调用。"
    if name.startswith("get_"):
        return "获取器函数：返回对象或状态。"
    if name.startswith("build_") or name.startswith("_build_"):
        return "构建器函数：把输入组装成中间对象。"
    if "validate" in name:
        return "校验函数：用于规则检查与错误拦截。"
    if name in {"run", "main"}:
        return "主入口函数：触发完整流程执行。"
    return "业务处理函数：实现该模块中的一个具体步骤。"


def _render_args_table(args: list[dict]) -> list[str]:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - args: list[dict]，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：list[str]
    - 执行步骤：
      1. 表达式执行：'Internal helper for "scripts/regenerate_zero_manual.py".'
      2. AnnAssign 语句
      3. 条件判断：if not args
      4. 表达式执行：lines.append('| 参数名 | 类型注解 | 默认值 | 说明 |')
      5. 表达式执行：lines.append('|---|---|---|---|')
      6. 循环处理：for item in args
    """


    lines: list[str] = []
    if not args:
        lines.append("无参数。")
        return lines
    lines.append("| 参数名 | 类型注解 | 默认值 | 说明 |")
    lines.append("|---|---|---|---|")
    for item in args:
        typ = item["annotation"] or "-"
        default = item["default"] or "-"
        lines.append(f"| `{item['name']}` | `{typ}` | `{default}` | {_param_desc(item['name'])} |")
    return lines


def _render_code_flow(callable_info: dict) -> list[str]:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - callable_info: dict，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：list[str]
    - 执行步骤：
      1. 表达式执行：'Internal helper for "scripts/regenerate_zero_manual.py".'
      2. AnnAssign 语句
      3. 变量赋值：stats <- callable_info['stats']
      4. 变量赋值：calls <- callable_info['calls'][:MAX_CALLS_SHOWN]
      5. 变量赋值：raises <- callable_info['raises']
      6. 表达式执行：lines.append('**代码结构要点（基于源码统计）**')
    """


    lines: list[str] = []
    stats = callable_info["stats"]
    calls = callable_info["calls"][:MAX_CALLS_SHOWN]
    raises = callable_info["raises"]

    lines.append("**代码结构要点（基于源码统计）**")
    lines.append(
        f"- 控制结构：`if={stats['if']}`、`for={stats['for']}`、"
        f"`while={stats['while']}`、`try={stats['try']}`、`return={stats['return']}`。"
    )
    if calls:
        lines.append(f"- 主要调用：{', '.join(f'`{name}`' for name in calls)}。")
    else:
        lines.append("- 主要调用：当前函数内部没有明显的外部函数调用。")
    if raises:
        lines.append(f"- 可能抛出异常（源码中显式 `raise`）：{', '.join(f'`{name}`' for name in raises)}。")
    else:
        lines.append("- 可能抛出异常：无显式 `raise`，但下游调用仍可能抛异常。")
    return lines


def _render_callable(
    callable_info: dict,
    *,
    title_prefix: str,
    is_test_file: bool,
) -> list[str]:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - callable_info: dict，默认=无默认值，说明：由调用方提供的业务参数。
      - title_prefix: str，默认=无默认值，说明：由调用方提供的业务参数。
      - is_test_file: bool，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：list[str]
    - 执行步骤：
      1. 表达式执行：'Internal helper for "scripts/regenerate_zero_manual.py".'
      2. AnnAssign 语句
      3. 表达式执行：lines.append(f"#### {title_prefix} `{callable_info['name']}`")
      4. 表达式执行：lines.append('')
      5. 表达式执行：lines.append(f"**定义位置** `{callable_info['path']}:{callable_info['line']}`")
      6. 表达式执行：lines.append('')
    """


    lines: list[str] = []
    lines.append(f"#### {title_prefix} `{callable_info['name']}`")
    lines.append("")
    lines.append(f"**定义位置** `{callable_info['path']}:{callable_info['line']}`")
    lines.append("")
    lines.append("**函数签名**")
    lines.append("```python")
    lines.append(callable_info["signature"])
    lines.append("```")
    lines.append("")
    lines.append("**作用说明**")
    lines.append(_callable_purpose(callable_info["name"], is_test_file))
    if callable_info["docstring"]:
        lines.append(f"- 源码 docstring：{callable_info['docstring']}")
    lines.append("")
    lines.append("**参数详解**")
    lines.extend(_render_args_table(callable_info["args"]))
    lines.append("")
    lines.append("**返回值说明**")
    lines.append(f"- {callable_info['return_summary']}")
    lines.append("")
    lines.append("**执行流程（按源码顺序）**")
    for step in callable_info["steps"]:
        lines.append(f"- {step}")
    lines.append("")
    lines.append("**关键局部变量**")
    if callable_info["local_vars"]:
        lines.append("- " + "、".join(f"`{name}`" for name in callable_info["local_vars"]))
    else:
        lines.append("- 该函数没有明显的局部变量定义，或主要通过调用下游函数完成工作。")
    lines.append("")
    lines.extend(_render_code_flow(callable_info))
    lines.append("")
    lines.append("**源码片段（真实代码）**")
    lines.append("```python")
    lines.append(callable_info["snippet"])
    lines.append("```")
    lines.append("")
    lines.append("**初学者调试建议**")
    lines.append("- 先在入口参数处打断点或打印入参。")
    lines.append("- 再跟踪“主要调用”列表中的函数，逐步确认数据流。")
    lines.append("- 若结果异常，优先检查分支条件和默认值是否符合预期。")
    lines.append("")
    return lines


def _render_file(file_info: dict) -> list[str]:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - file_info: dict，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：list[str]
    - 执行步骤：
      1. 表达式执行：'Internal helper for "scripts/regenerate_zero_manual.py".'
      2. 变量赋值：path <- file_info['path']
      3. 变量赋值：is_test_file <- path.startswith('tests/')
      4. AnnAssign 语句
      5. 表达式执行：lines.append(f'### 文件 `{path}`')
      6. 表达式执行：lines.append('')
    """


    path = file_info["path"]
    is_test_file = path.startswith("tests/")
    lines: list[str] = []
    lines.append(f"### 文件 `{path}`")
    lines.append("")
    lines.append("**文件用途**")
    lines.append(_file_purpose(path))
    lines.append("")
    if file_info["parse_error"]:
        lines.append("**解析状态**")
        lines.append(f"- 解析失败：`{file_info['parse_error']}`")
        lines.append("")
        return lines

    imports = file_info["imports"][:15]
    lines.append("**关键依赖导入（节选）**")
    if imports:
        for item in imports:
            lines.append(f"- `{item}`")
    else:
        lines.append("- 无显式导入。")
    lines.append("")

    lines.append("**结构概览**")
    lines.append(
        f"- 顶层函数数量：`{len(file_info['functions'])}`，"
        f"顶层类数量：`{len(file_info['classes'])}`。"
    )
    lines.append("")

    lines.append("**顶层函数逐个讲解**")
    if file_info["functions"]:
        for fn in file_info["functions"]:
            lines.extend(_render_callable(fn, title_prefix="函数", is_test_file=is_test_file))
    else:
        lines.append("- 无顶层函数。")
        lines.append("")

    lines.append("**类与方法逐个讲解**")
    if file_info["classes"]:
        for cls in file_info["classes"]:
            lines.append(f"#### 类 `{cls['name']}`")
            lines.append("")
            lines.append(f"- 定义位置：`{path}:{cls['line']}`")
            if cls["docstring"]:
                lines.append(f"- docstring：{cls['docstring']}")
            lines.append(f"- 方法数量：`{len(cls['methods'])}`")
            lines.append("")
            if cls["methods"]:
                for method in cls["methods"]:
                    lines.extend(_render_callable(method, title_prefix="方法", is_test_file=is_test_file))
            else:
                lines.append("- 该类无显式方法。")
                lines.append("")
    else:
        lines.append("- 无顶层类定义。")
        lines.append("")

    lines.append("**模块级执行逻辑（非函数代码）**")
    if file_info.get("module_has_runtime_code"):
        for step in file_info["module_steps"]:
            lines.append(f"- {step}")
        lines.append("")
        lines.append("**模块级源码片段**")
        lines.append("```python")
        lines.append(file_info.get("module_snippet", ""))
        lines.append("```")
        lines.append("")
    else:
        lines.append("- 该文件主要由函数/类定义组成，没有明显的模块级运行逻辑。")
        lines.append("")

    lines.append("**学习检查点**")
    lines.append("1. 这个文件最核心的入口函数/方法是哪一个？")
    lines.append("2. 该入口依赖了哪些关键下游调用？")
    lines.append("3. 当输出异常时，应优先排查哪个分支或参数？")
    lines.append("")
    return lines


def _render_chapter(chapter_id: str, files: list[dict]) -> str:
    """
    函数说明：
    - 作用：内部辅助函数，被同模块核心流程调用。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - chapter_id: str，默认=无默认值，说明：由调用方提供的业务参数。
      - files: list[dict]，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：str
    - 执行步骤：
      1. 表达式执行：'Internal helper for "scripts/regenerate_zero_manual.py".'
      2. 变量赋值：conf <- CHAPTERS[chapter_id]
      3. AnnAssign 语句
      4. 表达式执行：lines.append(f"# 第{chapter_id}章：{conf['title']}（函数级源码说明书）")
      5. 表达式执行：lines.append('')
      6. 表达式执行：lines.append('## 本章目标')
    """


    conf = CHAPTERS[chapter_id]
    lines: list[str] = []
    lines.append(f"# 第{chapter_id}章：{conf['title']}（函数级源码说明书）")
    lines.append("")
    lines.append("## 本章目标")
    lines.append(conf["goal"])
    lines.append("")
    lines.append("## 本章覆盖文件")
    for file_info in files:
        lines.append(f"- `{file_info['path']}`")
    lines.append("")
    lines.append("## 逐文件源码讲解")
    lines.append("")
    for file_info in files:
        lines.extend(_render_file(file_info))
    lines.append("## 本章实操建议")
    if chapter_id == "12":
        lines.append("运行评测脚本并对照函数逻辑理解指标变化：")
        lines.append("")
        lines.append("```powershell")
        lines.append(".\\.venv311\\Scripts\\python.exe -m app.eval.run_regression")
        lines.append(".\\.venv311\\Scripts\\python.exe -m app.eval.run_retrieval_eval")
        lines.append("```")
    elif chapter_id == "14":
        lines.append("先跑单文件测试再跑全量，观察失败如何映射到具体函数：")
        lines.append("")
        lines.append("```powershell")
        lines.append(".\\.venv311\\Scripts\\python.exe -m pytest -q tests\\test_generate.py")
        lines.append(".\\.venv311\\Scripts\\python.exe -m pytest -q")
        lines.append("```")
    else:
        lines.append("建议按“入口 -> 核心函数 -> 辅助函数 -> 测试覆盖”顺序阅读。")
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    """
    函数说明：
    - 作用：流程入口函数，负责驱动完整执行过程。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - 无显式参数。
    - 输出数据结构：None
    - 执行步骤：
      1. 表达式执行：'Main execution entrypoint.'
      2. 表达式执行：OUT_DIR.mkdir(parents=True, exist_ok=True)
      3. AnnAssign 语句
      4. 循环处理：for path in _iter_project_python_files()
      5. 循环处理：for (chapter_id, conf) in CHAPTERS.items()
      6. 表达式执行：print(f'Detailed docs regenerated: {OUT_DIR}')
    """


    OUT_DIR.mkdir(parents=True, exist_ok=True)

    chapter_files: dict[str, list[dict]] = {key: [] for key in CHAPTERS}
    for path in _iter_project_python_files():
        rel = path.relative_to(ROOT).as_posix()
        chapter_id = _chapter_for_path(rel)
        if chapter_id is None:
            continue
        chapter_files[chapter_id].append(_parse_file(path, rel))

    for chapter_id, conf in CHAPTERS.items():
        files = sorted(chapter_files[chapter_id], key=lambda item: item["path"])
        content = _render_chapter(chapter_id, files)
        (OUT_DIR / conf["file_name"]).write_text(content, encoding="utf-8")

    print(f"Detailed docs regenerated: {OUT_DIR}")


if __name__ == "__main__":
    main()
