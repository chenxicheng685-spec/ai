$ErrorActionPreference = "Stop"

$python = ".\.venv311\Scripts\python.exe"
if (-not (Test-Path $python)) {
  $python = "python"
}

Write-Host "[CI] Python:" $python
& $python -m pytest -q
& $python -m app.eval.run_regression --output data/eval/reports/regression_local_ci.json
& $python -m app.eval.run_retrieval_eval --output data/eval/reports/retrieval_local_ci.json

Write-Host "[CI] Gate passed."
