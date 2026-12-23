"""Taylor sin(x) recurrence helper for fast step & schedule computation."""

import math


def taylor_sin(x: float, terms: int = 6) -> float:
    """Evaluate sin(x) via Horner-style/recurrence Maclaurin terms."""
    if terms <= 0:
        return 0.0
    x2 = x * x
    term = float(x)
    total = term
    for k in range(1, terms):
        term *= -x2 / ((2 * k) * (2 * k + 1))
        total += term
    return total


def taylor_step_schedule(values: list[int], scale_x: float = 0.6, terms: int = 6) -> list[int]:
    """Compute rotation step counts (1..3) using recurrence sin(x) evaluations."""
    schedule = []
    for idx, _ in enumerate(values):
        mag = abs(taylor_sin(scale_x * (idx + 1), terms=terms))
        steps = 1 + (int(mag * 1000) % 3)
        schedule.append(steps)
    return schedule
