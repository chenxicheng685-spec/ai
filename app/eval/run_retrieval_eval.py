"""
模块说明：
- 职责：评测模块，负责回归测试与检索指标计算。
- 数据结构：
  - 本模块以流程函数为主，没有定义复杂类结构。
- 参数注入：以函数参数传递为主，由调用方显式注入依赖。
- 主要入口：
  - main
"""


from __future__ import annotations

import argparse
import json
from pathlib import Path

from app.eval.retrieval_eval_suite import run_retrieval_eval_suite


def main() -> int:
    """
    函数说明：
    - 作用：流程入口函数，负责驱动完整执行过程。
    - 参数注入：
      - 参数由调用方在函数调用时显式传入。
    - 输入数据结构：
      - 无显式参数。
    - 输出数据结构：int
    - 执行步骤：
      1. 表达式执行：'Main execution entrypoint.'
      2. 变量赋值：parser <- argparse.ArgumentParser(description='Run deterministic RAG retrieval benchmark.')
      3. 表达式执行：parser.add_argument('--dataset', default='data/eval/retrieval_cases.json', help='Path to retrieval benchmark dataset JSON.')
      4. 表达式执行：parser.add_argument('--output', default='data/eval/reports/retrieval_latest.json', help='Path to output report JSON.')
      5. 表达式执行：parser.add_argument('--max-cases', type=int, default=None, help='Optional max number of benchmark cases to run.')
      6. 表达式执行：parser.add_argument('--non-deterministic', action='store_true', help='Use current environment settings instead of deterministic overrides.')
    """


    parser = argparse.ArgumentParser(description="Run deterministic RAG retrieval benchmark.")
    parser.add_argument(
        "--dataset",
        default="data/eval/retrieval_cases.json",
        help="Path to retrieval benchmark dataset JSON.",
    )
    parser.add_argument(
        "--output",
        default="data/eval/reports/retrieval_latest.json",
        help="Path to output report JSON.",
    )
    parser.add_argument(
        "--max-cases",
        type=int,
        default=None,
        help="Optional max number of benchmark cases to run.",
    )
    parser.add_argument(
        "--non-deterministic",
        action="store_true",
        help="Use current environment settings instead of deterministic overrides.",
    )
    args = parser.parse_args()

    report = run_retrieval_eval_suite(
        dataset_path=Path(args.dataset),
        output_path=Path(args.output),
        deterministic=not args.non_deterministic,
        max_cases=args.max_cases,
    )
    summary = report["summary"]
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if summary.get("failedCases", 0) == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
