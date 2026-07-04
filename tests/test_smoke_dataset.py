import json
from pathlib import Path

from evalops.models import EvalCase


def test_smoke_dataset_exists():
    assert Path("evals/smoke_eval.jsonl").exists()


def test_smoke_dataset_is_valid_jsonl():
    path = Path("evals/smoke_eval.jsonl")
    lines = path.read_text(encoding="utf-8").splitlines()

    assert len(lines) >= 1
    for line in lines:
        record = json.loads(line)
        assert record["id"]
        assert record["question"]
        EvalCase.model_validate(record)
