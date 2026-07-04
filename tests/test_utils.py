from evalops.utils import token_overlap_ratio


def test_token_overlap_ratio_same_text_returns_one():
    assert token_overlap_ratio("alpha beta", "alpha beta") == 1.0


def test_token_overlap_ratio_partial_overlap_returns_between_zero_and_one():
    result = token_overlap_ratio("alpha beta", "alpha gamma")

    assert 0.0 < result < 1.0
    assert result == 0.5


def test_token_overlap_ratio_no_overlap_returns_zero():
    assert token_overlap_ratio("alpha beta", "gamma delta") == 0.0


def test_token_overlap_ratio_both_empty_returns_one():
    assert token_overlap_ratio("", "") == 1.0


def test_token_overlap_ratio_one_empty_returns_zero():
    assert token_overlap_ratio("", "alpha") == 0.0
    assert token_overlap_ratio("alpha", "") == 0.0


def test_token_overlap_ratio_is_case_insensitive():
    assert token_overlap_ratio("Alpha BETA", "alpha beta") == 1.0
