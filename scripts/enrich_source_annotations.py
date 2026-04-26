"""Rewrite source docstrings to detailed, beginner-friendly Chinese annotations.

This script updates module/class/function docstrings for all Python files under:
- app/
- tests/
- scripts/

It does not modify runtime logic statements.
"""

from __future__ import annotations

import ast
import re
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TARGET_PREFIXES = ("app/", "tests/", "scripts/")
SKIP_PARTS = {".venv", "__pycache__", ".git"}
SKIP_FILES = {
    "scripts/enrich_source_annotations.py",
}

CODING_RE = re.compile(r"^#.*coding[:=]\s*([-\w.]+)")
MAX_STEPS = 6


PARAM_HINTS = {
    "self": "类实例本身，由 Python 运行时自动传入。",
    "cls": "类对象本身，类方法调用时自动传入。",
    "payload": "请求体或业务载荷对象，通常来自 API 层输入。",
    "request": "HTTP 请求对象，通常由 FastAPI 注入。",
    "topic": "用户主题输入，用于检索和写作主线。",
    "queries": "查询语句集合，用于批量检索。",
    "query": "单条查询语句。",
    "candidates": "候选文献集合，待过滤和排序。",
    "ranked": "排序后的候选结果。",
    "summaries": "结构化摘要集合。",
    "references": "参考文献条目集合。",
    "chunks": "文档分块结果集合。",
    "documents": "抓取后的文档集合。",
    "namespace": "命名空间标识，用于隔离记忆或索引数据。",
    "limit": "数量上限控制参数。",
    "iteration": "当前循环/策略迭代轮次。",
    "max_iterations": "允许的最大迭代轮次。",
}


@dataclass
class EditAction:
    """One text replacement/insertion action applied by line range."""

    start_line: int
    end_line: int
    new_lines: list[str]


def iter_py_files() -> list[Path]:
    """Collect project Python files within selected source prefixes."""

    files: list[Path] = []
    for path in ROOT.rglob("*.py"):
        if any(part in SKIP_PARTS for part in path.parts):
            continue
        rel = path.relative_to(ROOT).as_posix()
        if rel in SKIP_FILES:
            continue
        if rel.startswith(TARGET_PREFIXES):
            files.append(path)
    return sorted(files)


def unparse_node(node: ast.AST | None) -> str:
    """Safely stringify AST node using ast.unparse."""

    if node is None:
        return ""
    try:
        return ast.unparse(node)
    except Exception:
        return ""


def first_doc_expr(body: list[ast.stmt]) -> ast.Expr | None:
    """Return first statement when it is a string literal docstring node."""

    if not body:
        return None
    first = body[0]
    if (
        isinstance(first, ast.Expr)
        and isinstance(getattr(first, "value", None), ast.Constant)
        and isinstance(first.value.value, str)
    ):
        return first
    return None


def module_insert_line(lines: list[str]) -> int:
    """Compute safe insertion line for module docstring."""

    idx = 0
    if lines and lines[0].startswith("#!"):
        idx += 1
    if idx < len(lines) and CODING_RE.match(lines[idx]):
        idx += 1
    return idx + 1


def body_indent(node: ast.AST) -> str:
    """Infer body indentation for class/function docstring insertion."""

    col = int(getattr(node, "col_offset", 0) or 0)
    return " " * (col + 4)


def parse_path_role(rel_path: str) -> str:
    """Describe module responsibility by path prefix."""

    if rel_path.startswith("app/api/"):
        return "HTTP 路由与请求入口，负责参数接收、调用下游服务、返回响应。"
    if rel_path.startswith("app/core/"):
        return "核心基础设施模块，提供配置、响应封装等全局能力。"
    if rel_path.startswith("app/orchestrator/"):
        return "Agent 主流程编排模块，负责多步骤决策与执行串联。"
    if rel_path.startswith("app/tools/"):
        return "工具层模块，提供检索、摘要、写作等可调用能力。"
    if rel_path.startswith("app/services/"):
        return "服务策略模块，承载校验、重排、质量门禁等业务规则。"
    if rel_path.startswith("app/rag/"):
        return "RAG 检索增强模块，负责分块、索引、召回、混合排序。"
    if rel_path.startswith("app/mcp/"):
        return "MCP 适配层，暴露工具/资源调用协议与统一接口。"
    if rel_path.startswith("app/skills/"):
        return "技能抽象层，封装可复用能力并提供注册/分发机制。"
    if rel_path.startswith("app/memory/"):
        return "记忆模块，负责历史上下文写入、检索与命名空间隔离。"
    if rel_path.startswith("app/eval/"):
        return "评测模块，负责回归测试与检索指标计算。"
    if rel_path.startswith("app/schemas/"):
        return "数据模型定义模块，约束请求/响应与内部结构字段。"
    if rel_path.startswith("app/data/"):
        return "数据样本或离线语料模块，提供开发与测试使用的数据。"
    if rel_path.startswith("tests/"):
        return "测试模块，通过断言验证业务行为与边界条件。"
    if rel_path.startswith("scripts/"):
        return "脚本模块，用于自动化执行、文档生成或 CI 辅助任务。"
    return "业务模块，承担项目中的特定职责。"


def collect_module_data_structures(tree: ast.Module) -> list[str]:
    """Collect concise data-structure facts from class declarations."""

    facts: list[str] = []
    for node in tree.body:
        if not isinstance(node, ast.ClassDef):
            continue
        base_names = [unparse_node(b) for b in node.bases if unparse_node(b)]
        fields: list[str] = []
        for child in node.body:
            if isinstance(child, ast.AnnAssign) and isinstance(child.target, ast.Name):
                type_str = unparse_node(child.annotation) or "Any"
                fields.append(f"{child.target.id}: {type_str}")
            elif isinstance(child, ast.Assign):
                for t in child.targets:
                    if isinstance(t, ast.Name):
                        fields.append(f"{t.id}: 未显式类型")
        base_str = f" (继承 {', '.join(base_names)})" if base_names else ""
        if fields:
            facts.append(f"{node.name}{base_str}，字段示例：{', '.join(fields[:4])}")
        else:
            facts.append(f"{node.name}{base_str}，以方法行为为主。")
    return facts


def collect_module_injection(tree: ast.Module) -> str:
    """Infer injection style used by module."""

    calls: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                calls.add(node.func.id)
            elif isinstance(node.func, ast.Attribute):
                calls.add(node.func.attr)
    hints: list[str] = []
    if "Depends" in calls:
        hints.append("包含 FastAPI `Depends`，使用依赖注入装配服务对象。")
    if "get_settings" in calls:
        hints.append("通过 `get_settings` 注入环境配置参数。")
    if "Field" in calls:
        hints.append("通过 Pydantic `Field` 注入字段约束与默认值。")
    if not hints:
        return "以函数参数传递为主，由调用方显式注入依赖。"
    return "；".join(hints)


def collect_module_entrypoints(tree: ast.Module) -> list[str]:
    """Collect top-level callables as module entry hints."""

    names: list[str] = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.append(node.name)
    return names[:8]


def build_module_doc(rel_path: str, tree: ast.Module) -> list[str]:
    """Build detailed module docstring content lines."""

    role = parse_path_role(rel_path)
    data_facts = collect_module_data_structures(tree)
    inject = collect_module_injection(tree)
    entries = collect_module_entrypoints(tree)
    lines = [
        "模块说明：",
        f"- 职责：{role}",
        "- 数据结构：",
    ]
    if data_facts:
        lines.extend([f"  - {item}" for item in data_facts[:6]])
    else:
        lines.append("  - 本模块以流程函数为主，没有定义复杂类结构。")
    lines.extend(
        [
            f"- 参数注入：{inject}",
            "- 主要入口：",
        ]
    )
    if entries:
        lines.extend([f"  - {name}" for name in entries])
    else:
        lines.append("  - 无显式顶层入口。")
    return lines


def extract_fields_from_class(node: ast.ClassDef) -> list[str]:
    """Extract class fields for docstring data-structure section."""

    fields: list[str] = []
    for child in node.body:
        if isinstance(child, ast.AnnAssign) and isinstance(child.target, ast.Name):
            fields.append(f"{child.target.id}: {unparse_node(child.annotation) or 'Any'}")
        elif isinstance(child, ast.Assign):
            for t in child.targets:
                if isinstance(t, ast.Name):
                    fields.append(f"{t.id}: 未显式类型")
    return fields[:8]


def class_role(node: ast.ClassDef, rel_path: str) -> str:
    """Infer class role text from naming and module context."""

    base_names = [unparse_node(b) for b in node.bases if unparse_node(b)]
    if any("BaseModel" in b for b in base_names):
        return "Pydantic 数据模型，用于请求/响应或内部对象结构校验。"
    if "Protocol" in base_names:
        return "协议接口类，用于约束实现方的方法签名。"
    if "tests/" in rel_path and node.name.startswith("Test"):
        return "测试类，组织一组相关断言场景。"
    return "业务类，封装状态与相关方法。"


def build_class_doc(node: ast.ClassDef, rel_path: str) -> list[str]:
    """Build class docstring content lines."""

    lines = [
        "类说明：",
        f"- 作用：{class_role(node, rel_path)}",
        "- 数据结构：",
    ]
    fields = extract_fields_from_class(node)
    if fields:
        lines.extend([f"  - {field}" for field in fields])
    else:
        lines.append("  - 本类主要通过方法行为表达逻辑，字段较少或动态生成。")
    lines.append("- 参数注入：实例化参数由调用方构造并传入。")
    return lines


def stmt_brief(stmt: ast.stmt) -> str:
    """Convert one statement to a short Chinese step description."""

    if isinstance(stmt, ast.Assign):
        return f"变量赋值：{unparse_node(stmt.targets[0])} <- {unparse_node(stmt.value)}"
    if isinstance(stmt, ast.If):
        return f"条件判断：if {unparse_node(stmt.test)}"
    if isinstance(stmt, (ast.For, ast.AsyncFor)):
        return f"循环处理：for {unparse_node(stmt.target)} in {unparse_node(stmt.iter)}"
    if isinstance(stmt, ast.Try):
        return "异常处理：try/except 分支控制"
    if isinstance(stmt, ast.Return):
        return f"结果返回：return {unparse_node(stmt.value)}"
    if isinstance(stmt, ast.Expr):
        return f"表达式执行：{unparse_node(stmt.value)}"
    if isinstance(stmt, ast.With):
        return "上下文管理：with 资源上下文执行"
    return f"{stmt.__class__.__name__} 语句"


def function_role(node: ast.FunctionDef | ast.AsyncFunctionDef, rel_path: str) -> str:
    """Infer function role text from name/decorator/path."""

    name = node.name
    if name.startswith("test_"):
        return "测试用例函数，用于断言目标行为是否符合预期。"
    if name in {"main", "run"}:
        return "流程入口函数，负责驱动完整执行过程。"
    if name.startswith("_"):
        return "内部辅助函数，被同模块核心流程调用。"
    decos = [unparse_node(d) for d in node.decorator_list]
    if any(".get(" in d or ".post(" in d or ".put(" in d or ".delete(" in d for d in decos):
        return "API 路由处理函数，接收请求参数并返回结构化响应。"
    if rel_path.startswith("app/orchestrator/"):
        return "编排函数，负责衔接工具调用与状态推进。"
    if rel_path.startswith("app/rag/"):
        return "RAG 处理函数，承担分块/召回/排序等检索增强步骤。"
    return "业务处理函数，完成一个明确的子任务。"


def detect_injection_for_callable(node: ast.FunctionDef | ast.AsyncFunctionDef) -> list[str]:
    """Explain how parameters are injected into callable."""

    hints: list[str] = []
    for arg, default in zip(
        node.args.args[-len(node.args.defaults) :] if node.args.defaults else [],
        node.args.defaults,
        strict=False,
    ):
        default_str = unparse_node(default)
        if "Depends(" in default_str:
            hints.append(f"{arg.arg} 通过 FastAPI Depends 注入：{default_str}")
    if node.name in {"__init__"}:
        hints.append("构造函数参数由实例化调用方注入。")
    if not hints:
        hints.append("参数由调用方在函数调用时显式传入。")
    return hints


def build_param_lines(node: ast.FunctionDef | ast.AsyncFunctionDef) -> list[str]:
    """Create parameter explanation lines with types and hints."""

    lines: list[str] = []
    args = node.args
    ordered = list(args.posonlyargs) + list(args.args) + list(args.kwonlyargs)
    defaults = [None] * (len(ordered) - len(args.defaults)) + list(args.defaults)
    for arg, default in zip(ordered, defaults, strict=False):
        name = arg.arg
        typ = unparse_node(arg.annotation) or "Any"
        default_str = unparse_node(default) if default is not None else "无默认值"
        desc = PARAM_HINTS.get(name, "由调用方提供的业务参数。")
        lines.append(f"  - {name}: {typ}，默认={default_str}，说明：{desc}")
    if args.vararg is not None:
        lines.append(f"  - *{args.vararg.arg}: 可变位置参数集合。")
    if args.kwarg is not None:
        lines.append(f"  - **{args.kwarg.arg}: 可变关键字参数集合。")
    if not lines:
        lines.append("  - 无显式参数。")
    return lines


def build_function_doc(
    node: ast.FunctionDef | ast.AsyncFunctionDef,
    rel_path: str,
) -> list[str]:
    """Build detailed function/method docstring content lines."""

    role = function_role(node, rel_path)
    ret = unparse_node(node.returns) or "未显式标注（通常为 Any 或 None）"
    step_lines = [stmt_brief(stmt) for stmt in node.body[:MAX_STEPS]]
    lines = [
        "函数说明：",
        f"- 作用：{role}",
        "- 参数注入：",
    ]
    lines.extend([f"  - {item}" for item in detect_injection_for_callable(node)])
    lines.extend(
        [
            "- 输入数据结构：",
        ]
    )
    lines.extend(build_param_lines(node))
    lines.extend(
        [
            f"- 输出数据结构：{ret}",
            "- 执行步骤：",
        ]
    )
    if step_lines:
        for idx, step in enumerate(step_lines, start=1):
            lines.append(f"  {idx}. {step}")
    else:
        lines.append("  1. 当前函数体为空。")
    return lines


def make_docstring_block(indent: str, content_lines: list[str]) -> list[str]:
    """Render final docstring block with consistent indentation."""

    out = [f'{indent}"""']
    out.extend([f"{indent}{line}" for line in content_lines])
    out.append(f'{indent}"""')
    out.append("")
    return out


def create_replace_action(
    expr_node: ast.Expr | None,
    insert_line: int,
    doc_lines: list[str],
    indent: str,
) -> EditAction:
    """Create insertion or replacement action for a docstring block."""

    block = make_docstring_block(indent, doc_lines)
    if expr_node is None:
        return EditAction(start_line=insert_line, end_line=insert_line - 1, new_lines=block)
    start = int(getattr(expr_node, "lineno", insert_line))
    end = int(getattr(expr_node, "end_lineno", start))
    return EditAction(start_line=start, end_line=end, new_lines=block)


def build_actions_for_file(source: str, rel_path: str) -> list[EditAction]:
    """Build all docstring rewrite actions for one file."""

    tree = ast.parse(source)
    lines = source.splitlines()
    actions: list[EditAction] = []

    # Module docstring.
    mod_doc_expr = first_doc_expr(tree.body)
    mod_insert_line = module_insert_line(lines)
    actions.append(
        create_replace_action(
            mod_doc_expr,
            mod_insert_line,
            build_module_doc(rel_path, tree),
            indent="",
        )
    )

    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            cls_doc_expr = first_doc_expr(node.body)
            cls_insert_line = int(getattr(node.body[0], "lineno", node.lineno + 1))
            actions.append(
                create_replace_action(
                    cls_doc_expr,
                    cls_insert_line,
                    build_class_doc(node, rel_path),
                    indent=body_indent(node),
                )
            )
            for child in node.body:
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    fn_doc_expr = first_doc_expr(child.body)
                    fn_insert_line = int(getattr(child.body[0], "lineno", child.lineno + 1))
                    actions.append(
                        create_replace_action(
                            fn_doc_expr,
                            fn_insert_line,
                            build_function_doc(child, rel_path),
                            indent=body_indent(child),
                        )
                    )
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            fn_doc_expr = first_doc_expr(node.body)
            fn_insert_line = int(getattr(node.body[0], "lineno", node.lineno + 1))
            actions.append(
                create_replace_action(
                    fn_doc_expr,
                    fn_insert_line,
                    build_function_doc(node, rel_path),
                    indent=body_indent(node),
                )
            )
    return actions


def apply_actions(source: str, actions: list[EditAction]) -> str:
    """Apply actions from bottom to top to keep line offsets valid."""

    lines = source.splitlines()
    for action in sorted(actions, key=lambda a: a.start_line, reverse=True):
        start = action.start_line - 1
        if action.end_line >= action.start_line:
            end = action.end_line
            lines[start:end] = action.new_lines
        else:
            lines[start:start] = action.new_lines
    return "\n".join(lines) + ("\n" if source.endswith("\n") else "")


def rewrite_file(path: Path) -> int:
    """Rewrite one file and return number of changed lines (rough count)."""

    rel = path.relative_to(ROOT).as_posix()
    source_raw = path.read_text(encoding="utf-8", errors="ignore")
    source = source_raw.lstrip("\ufeff")
    try:
        actions = build_actions_for_file(source, rel)
    except SyntaxError:
        print(f"[skip-syntax] {rel}")
        return 0
    new_source = apply_actions(source, actions)
    if new_source == source:
        return 0
    path.write_text(new_source, encoding="utf-8")
    return abs(len(new_source.splitlines()) - len(source.splitlines()))


def main() -> None:
    """Run rewrite for all target Python source files."""

    touched = 0
    for path in iter_py_files():
        delta = rewrite_file(path)
        if delta >= 0:
            touched += 1
            print(f"[annotated] {path.relative_to(ROOT).as_posix()}")
    print(f"Done. Processed files={touched}")


if __name__ == "__main__":
    main()
