from __future__ import annotations

import argparse
import json
from pathlib import Path

from app.eval.regression_suite import run_regression_suite


def main() -> int:
    parser = argparse.ArgumentParser(description="Run deterministic regression evaluation suite.")
    parser.add_argument(
        "--dataset",
        default="data/eval/regression_cases.json",
        help="Path to regression dataset JSON.",
    )
    parser.add_argument(
        "--output",
        default="data/eval/reports/regression_latest.json",
        help="Path to output report JSON.",
    )
    parser.add_argument(
        "--max-cases",
        type=int,
        default=None,
        help="Optional max number of cases to run.",
    )
    parser.add_argument(
        "--non-deterministic",
        action="store_true",
        help="Use current environment settings instead of deterministic overrides.",
    )
    args = parser.parse_args()

    report = run_regression_suite(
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

