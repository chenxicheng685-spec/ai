"""
模块说明：
- 职责：脚本模块，用于自动化执行、文档生成或 CI 辅助任务。
- 数据结构：
  - InsertAction，字段示例：line_no: int, lines: list[str]
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - InsertAction
  - iter_python_files
  - has_docstring
  - module_docstring_text
  - function_docstring_text
  - class_docstring_text
  - compute_module_insert_line
  - leading_indent_of_line
"""


from __future__ import annotations

import ast
import re
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TARGET_DIRS = ("app", "tests", "scripts")
SKIP_FILES = {
    "scripts/add_code_annotations.py",
}


CODING_RE = re.compile(r"^#.*coding[:=]\s*([-\w.]+)")


@dataclass
class InsertAction:
    """
    类说明：
    - 作用：业务类，封装状态与相关方法。
    - 数据结构：
      - line_no: int
      - lines: list[str]
    - 参数注入：实例化参数由调用方构造并传入。
    """


    line_no: int
    lines: list[str]


def iter_python_files() -> list[Path]:
    """
    函数说明：
    - 作用：业务处理函数，完成一个明确的子任务。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - 无显式参数。
    - 输出数据结构：list[Path]
    - 执行步骤：
      1. 表达式执行：'Collect all Python files under configured target directories.'
      2. AnnAssign 语句
      3. 循环处理：for base in TARGET_DIRS
      4. 结果返回：return sorted(files)
    """


    files: list[Path] = []
    for base in TARGET_DIRS:
        root = ROOT / base
        if not root.exists():
            continue
        for path in root.rglob("*.py"):
            rel = path.relative_to(ROOT).as_posix()
            if "__pycache__" in path.parts:
                continue
            if rel in SKIP_FILES:
                continue
            files.append(path)
    return sorted(files)


def has_docstring(node: ast.AST) -> bool:
    """
    函数说明：
    - 作用：业务处理函数，完成一个明确的子任务。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - node: ast.AST，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：bool
    - 执行步骤：
      1. 表达式执行：'Return True when a module/class/function already has a docstring.'
      2. 条件判断：if isinstance(node, ast.Module)
      3. 变量赋值：body <- getattr(node, 'body', None)
      4. 条件判断：if not body
      5. 变量赋值：first <- body[0]
      6. 结果返回：return isinstance(first, ast.Expr) and isinstance(getattr(first, 'value', None), ast.Constant) and isinstance(first.value.value, str)
    """


    if isinstance(node, ast.Module):
        return ast.get_docstring(node) is not None
    body = getattr(node, "body", None)
    if not body:
        return False
    first = body[0]
    return (
        isinstance(first, ast.Expr)
        and isinstance(getattr(first, "value", None), ast.Constant)
        and isinstance(first.value.value, str)
    )


def module_docstring_text(rel_path: str) -> str:
    """
    函数说明：
    - 作用：业务处理函数，完成一个明确的子任务。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - rel_path: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：str
    - 执行步骤：
      1. 表达式执行：'Build a concise module-level docstring from relative path.'
      2. 条件判断：if rel_path.startswith('tests/')
      3. 条件判断：if rel_path.startswith('scripts/')
      4. 结果返回：return f'Application module: "{rel_path}".'
    """


    if rel_path.startswith("tests/"):
        return f'Test module for "{rel_path}".'
    if rel_path.startswith("scripts/"):
        return f'Utility script module: "{rel_path}".'
    return f'Application module: "{rel_path}".'


def function_docstring_text(
    node: ast.FunctionDef | ast.AsyncFunctionDef,
    *,
    class_name: str | None,
    rel_path: str,
) -> str:
    """
    函数说明：
    - 作用：业务处理函数，完成一个明确的子任务。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - node: ast.FunctionDef | ast.AsyncFunctionDef，默认=无默认值，说明：由调用方提供的业务参数。
      - class_name: str | None，默认=无默认值，说明：由调用方提供的业务参数。
      - rel_path: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：str
    - 执行步骤：
      1. 表达式执行：'Build a concise callable docstring based on name and context.'
      2. 变量赋值：name <- node.name
      3. 条件判断：if name.startswith('test_')
      4. 条件判断：if name.startswith('_')
      5. 条件判断：if name in {'run', 'main'}
      6. 条件判断：if class_name
    """


    name = node.name
    if name.startswith("test_"):
        return "Test case entrypoint for behavior verification."
    if name.startswith("_"):
        return f'Internal helper for "{rel_path}".'
    if name in {"run", "main"}:
        return "Main execution entrypoint."
    if class_name:
        return f'Method "{name}" of class "{class_name}".'
    return f'Business function "{name}".'


def class_docstring_text(node: ast.ClassDef, rel_path: str) -> str:
    """
    函数说明：
    - 作用：业务处理函数，完成一个明确的子任务。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - node: ast.ClassDef，默认=无默认值，说明：由调用方提供的业务参数。
      - rel_path: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：str
    - 执行步骤：
      1. 表达式执行：'Build a concise class docstring.'
      2. 结果返回：return f'Class "{node.name}" defined in "{rel_path}".'
    """


    return f'Class "{node.name}" defined in "{rel_path}".'


def compute_module_insert_line(lines: list[str]) -> int:
    """
    函数说明：
    - 作用：业务处理函数，完成一个明确的子任务。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - lines: list[str]，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：int
    - 执行步骤：
      1. 表达式执行：'Compute insertion line for a module docstring after header markers.'
      2. 变量赋值：idx <- 0
      3. 条件判断：if lines and lines[0].startswith('#!')
      4. 条件判断：if idx < len(lines) and CODING_RE.match(lines[idx])
      5. 结果返回：return idx + 1
    """


    idx = 0
    if lines and lines[0].startswith("#!"):
        idx += 1
    if idx < len(lines) and CODING_RE.match(lines[idx]):
        idx += 1
    return idx + 1


def leading_indent_of_line(lines: list[str], line_no: int) -> str:
    """
    函数说明：
    - 作用：业务处理函数，完成一个明确的子任务。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - lines: list[str]，默认=无默认值，说明：由调用方提供的业务参数。
      - line_no: int，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：str
    - 执行步骤：
      1. 表达式执行：'Read indentation from an existing line.'
      2. 条件判断：if line_no <= 0 or line_no > len(lines)
      3. 变量赋值：raw <- lines[line_no - 1]
      4. 结果返回：return raw[:len(raw) - len(raw.lstrip(' \t'))]
    """


    if line_no <= 0 or line_no > len(lines):
        return ""
    raw = lines[line_no - 1]
    return raw[: len(raw) - len(raw.lstrip(" \t"))]


def body_indent(node: ast.AST, lines: list[str], fallback_line: int) -> str:
    """
    函数说明：
    - 作用：业务处理函数，完成一个明确的子任务。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - node: ast.AST，默认=无默认值，说明：由调用方提供的业务参数。
      - lines: list[str]，默认=无默认值，说明：由调用方提供的业务参数。
      - fallback_line: int，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：str
    - 执行步骤：
      1. 表达式执行：'Infer function/class body indentation conservatively.'
      2. 变量赋值：col <- int(getattr(node, 'col_offset', 0) or 0)
      3. 条件判断：if col >= 0
      4. 结果返回：return leading_indent_of_line(lines, fallback_line)
    """

    col = int(getattr(node, "col_offset", 0) or 0)
    if col >= 0:
        return " " * (col + 4)
    return leading_indent_of_line(lines, fallback_line)


def build_actions(source: str, rel_path: str) -> list[InsertAction]:
    """
    函数说明：
    - 作用：业务处理函数，完成一个明确的子任务。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - source: str，默认=无默认值，说明：由调用方提供的业务参数。
      - rel_path: str，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：list[InsertAction]
    - 执行步骤：
      1. 表达式执行：'Analyze AST and build insertion actions for missing docstrings.'
      2. 变量赋值：tree <- ast.parse(source)
      3. 变量赋值：lines <- source.splitlines()
      4. AnnAssign 语句
      5. 条件判断：if not has_docstring(tree)
      6. 循环处理：for node in tree.body
    """


    tree = ast.parse(source)
    lines = source.splitlines()
    actions: list[InsertAction] = []

    if not has_docstring(tree):
        insert_line = compute_module_insert_line(lines)
        actions.append(
            InsertAction(
                line_no=insert_line,
                lines=[f'"""{module_docstring_text(rel_path)}"""', ""],
            )
        )

    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            if not has_docstring(node) and node.body:
                line_no = int(getattr(node.body[0], "lineno", node.lineno))
                indent = leading_indent_of_line(lines, line_no)
                actions.append(
                    InsertAction(
                        line_no=line_no,
                        lines=[f'{indent}"""{class_docstring_text(node, rel_path)}"""', ""],
                    )
                )

            for child in node.body:
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    if has_docstring(child) or not child.body:
                        continue
                    line_no = int(getattr(child.body[0], "lineno", child.lineno))
                    indent = body_indent(child, lines, line_no)
                    summary = function_docstring_text(
                        child,
                        class_name=node.name,
                        rel_path=rel_path,
                    )
                    actions.append(
                        InsertAction(
                            line_no=line_no,
                            lines=[f'{indent}"""{summary}"""', ""],
                        )
                    )

        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if has_docstring(node) or not node.body:
                continue
            line_no = int(getattr(node.body[0], "lineno", node.lineno))
            indent = body_indent(node, lines, line_no)
            summary = function_docstring_text(
                node,
                class_name=None,
                rel_path=rel_path,
            )
            actions.append(
                InsertAction(
                    line_no=line_no,
                    lines=[f'{indent}"""{summary}"""', ""],
                )
            )

    return actions


def apply_actions(source: str, actions: list[InsertAction]) -> str:
    """
    函数说明：
    - 作用：业务处理函数，完成一个明确的子任务。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - source: str，默认=无默认值，说明：由调用方提供的业务参数。
      - actions: list[InsertAction]，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：str
    - 执行步骤：
      1. 表达式执行：'Apply insertion actions from bottom to top to preserve line numbers.'
      2. 变量赋值：lines <- source.splitlines()
      3. 变量赋值：actions_sorted <- sorted(actions, key=lambda x: x.line_no, reverse=True)
      4. 循环处理：for action in actions_sorted
      5. 结果返回：return '\n'.join(lines) + ('\n' if source.endswith('\n') else '')
    """


    lines = source.splitlines()
    actions_sorted = sorted(actions, key=lambda x: x.line_no, reverse=True)
    for action in actions_sorted:
        insert_at = max(0, min(len(lines), action.line_no - 1))
        lines[insert_at:insert_at] = action.lines
    return "\n".join(lines) + ("\n" if source.endswith("\n") else "")


def process_file(path: Path) -> int:
    """
    函数说明：
    - 作用：业务处理函数，完成一个明确的子任务。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - path: Path，默认=无默认值，说明：由调用方提供的业务参数。
    - 输出数据结构：int
    - 执行步骤：
      1. 表达式执行：'Annotate one file and return number of inserted docstrings.'
      2. 变量赋值：rel <- path.relative_to(ROOT).as_posix()
      3. 变量赋值：source_raw <- path.read_text(encoding='utf-8')
      4. 变量赋值：source <- source_raw.lstrip('\ufeff')
      5. 异常处理：try/except 分支控制
      6. 条件判断：if not actions
    """


    rel = path.relative_to(ROOT).as_posix()
    source_raw = path.read_text(encoding="utf-8")
    source = source_raw.lstrip("\ufeff")
    try:
        actions = build_actions(source, rel)
    except SyntaxError:
        print(f"[skip-syntax] {rel}")
        return 0
    if not actions:
        return 0
    new_source = apply_actions(source, actions)
    path.write_text(new_source, encoding="utf-8")
    return len(actions)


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
      1. 表达式执行：'Run bulk annotation across all target files.'
      2. 变量赋值：total_files <- 0
      3. 变量赋值：total_inserts <- 0
      4. 循环处理：for path in iter_python_files()
      5. 表达式执行：print(f'Done. Annotated files={total_files}, inserted docstrings={total_inserts}')
    """


    total_files = 0
    total_inserts = 0
    for path in iter_python_files():
        inserted = process_file(path)
        if inserted > 0:
            total_files += 1
            total_inserts += inserted
            print(f"[annotated] {path.relative_to(ROOT).as_posix()} (+{inserted})")
    print(f"Done. Annotated files={total_files}, inserted docstrings={total_inserts}")


if __name__ == "__main__":
    main()
