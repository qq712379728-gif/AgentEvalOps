"""Small deterministic text utilities for AgentEvalOps graders."""


def token_overlap_ratio(text1: str, text2: str) -> float:
    """Return simple token overlap ratio between two strings."""
    tokens1 = {token for token in text1.lower().split() if token}
    tokens2 = {token for token in text2.lower().split() if token}

    if not tokens1 and not tokens2:
        return 1.0
    if not tokens1 or not tokens2:
        return 0.0

    return len(tokens1.intersection(tokens2)) / len(tokens2)
