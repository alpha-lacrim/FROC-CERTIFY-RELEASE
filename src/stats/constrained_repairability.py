"""Exact integer count conversion extracted from the original module, 28 December 2026."""
from fractions import Fraction
import numpy as np

def count_constraint(value: float, denominator: int, *, ceiling: bool) -> int:
    """Exact ceil/floor of a decimal-configured ratio times an integer count."""
    if not np.isfinite(value) or value < 0 or denominator < 0:
        raise ValueError("Ratio and denominator must be nonnegative and finite")
    f = Fraction(str(value)) * int(denominator)
    return -(-f.numerator // f.denominator) if ceiling else f.numerator // f.denominator
