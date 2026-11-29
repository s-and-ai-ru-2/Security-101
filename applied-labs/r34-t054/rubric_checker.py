def check_rubric(criteria_met: list[bool]) -> dict:
    """Evaluate a list of boolean rubric criteria for a security scenario."""
    if not criteria_met:
        return {"score": 0, "total": 0, "passed": False}
    score = sum(1 for item in criteria_met if item)
    total = len(criteria_met)
    return {
        "score": score,
        "total": total,
        "passed": score == total,
    }
