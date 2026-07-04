import json
from pathlib import Path

from evalops.models import EvalCase

SMOKE_DATASET = Path("datasets/smoke_eval.jsonl")


def test_smoke_dataset_exists():
    assert SMOKE_DATASET.exists()


def test_smoke_dataset_is_jsonl():
    lines = SMOKE_DATASET.read_text(encoding="utf-8").splitlines()

    for line in lines:
        record = json.loads(line)
        assert record["id"]
        assert record["question"]
        EvalCase.model_validate(record)


def test_smoke_dataset_has_at_least_three_cases():
    lines = SMOKE_DATASET.read_text(encoding="utf-8").splitlines()

    assert len(lines) >= 3
