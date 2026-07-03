from pathlib import Path

import pytest

from evalops.loader import load_eval_cases


def test_load_eval_cases_reads_sample_case():
    cases = load_eval_cases("evals/sample_eval.jsonl")

    assert len(cases) == 1
    assert cases[0].id
    assert cases[0].question == "如何重置 VPN 密码？"
    assert cases[0].expected_route == "support_agent"
    assert cases[0].expected_tools == []
    assert cases[0].must_have_citation is True


def test_load_eval_cases_missing_file_raises_file_not_found():
    missing_path = Path("evals/does-not-exist.jsonl")

    with pytest.raises(FileNotFoundError):
        load_eval_cases(missing_path)
