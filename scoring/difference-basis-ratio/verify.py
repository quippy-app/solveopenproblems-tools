"""Find the consecutive prefix of positive differences and score |B|² divided by its length."""

import json
import sys
from fractions import Fraction
from itertools import combinations

MAX_BYTES = 28000
MAX_POINTS = 2000

def verify(data):
    lines = data.splitlines()
    if not 2 <= len(lines) <= MAX_POINTS:
        raise ValueError("The submission has the wrong number of integers.")
    if any(not t.isdigit() or len(t) > 12 for t in lines):
        raise ValueError("Each line must contain one nonnegative decimal integer of up to 12 digits.")
    values = sorted(map(int, lines))
    if len(set(values)) != len(values):
        raise ValueError("The same integer occurs more than once.")

    # The covered prefix cannot be longer than the number of unordered pairs.
    # Leave a zero sentinel so that index() always finds the first gap.
    pairs = len(values) * (len(values) - 1) // 2
    seen = bytearray(pairs + 2)
    for smaller, larger in combinations(values, 2):
        difference = larger - smaller
        if difference <= pairs:
            seen[difference] = 1
    length = seen.index(0, 1) - 1
    if length == 0:
        raise ValueError("The difference 1 is missing.")
    score = Fraction(len(values)**2, length)
    return f"{score.numerator}/{score.denominator}"

def main():
    data = sys.stdin.buffer.read(MAX_BYTES + 1)
    try:
        if len(data) > MAX_BYTES:
            raise ValueError("Submission exceeds the byte limit.")
        if not data.isascii() or any(c < 32 and c not in (9, 10, 13) for c in data):
            raise ValueError("Use plain ASCII text.")
        score = verify(data)
    except ValueError as error:
        result = {"valid": False, "score": None, "message": str(error)}
    else:
        result = {"valid": True, "score": score, "message": "The construction is valid."}
    print(json.dumps(result, separators=(",", ":")))


if __name__ == "__main__":
    main()
