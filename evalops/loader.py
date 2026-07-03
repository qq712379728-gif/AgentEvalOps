from __future__ import annotations

import json
from pathlib import Path

from pydantic import ValidationError

from evalops.models import EvalCase


def load_eval_cases(path: str | Path) -> list[EvalCase]:
    eval_path = Path(path)
    if not eval_path.exists():
        raise FileNotFoundError(f"Eval file not found: {eval_path}")

    cases: list[EvalCase] = []
    for line_number, line in enumerate(eval_path.read_text(encoding="utf-8").splitlines(), start=1):
        stripped = line.strip()
        if not stripped:
            continue
        try:
            cases.append(EvalCase.model_validate(json.loads(stripped)))
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON on line {line_number} in {eval_path}") from exc
        except ValidationError as exc:
            raise ValueError(f"Invalid eval case on line {line_number} in {eval_path}") from exc

    if not cases:
        raise ValueError(f"Eval file contains no cases: {eval_path}")

    return cases
