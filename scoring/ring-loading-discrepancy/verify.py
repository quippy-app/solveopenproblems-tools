"""Compute the minimum, over every routing, of its maximum absolute imbalance over all cuts."""

import json
import sys
import re
from fractions import Fraction
from itertools import product

MAX_BYTES = 600
MAX_PAIRS = 18

def verify(data):
    lines = data.splitlines()
    if not 2 <= len(lines) <= MAX_PAIRS + 1:
        raise ValueError("The submission has the wrong number of pairs.")
    if re.fullmatch(rb"[1-9][0-9]{0,11}", lines[0]) is None:
        raise ValueError("The first line must be a positive denominator of up to 12 digits.")
    denominator = int(lines[0])
    choices = []
    for line in lines[1:]:
        tokens = line.split()
        if len(tokens) != 2:
            raise ValueError("Each row must give exactly two numerators.")
        if any(len(t) > 12 or not t.isdigit() for t in tokens):
            raise ValueError("Numerators must be nonnegative decimal integers of up to 12 digits.")
        u, v = map(int, tokens)
        if u + v > denominator:
            raise ValueError("A pair has sum greater than one.")
        choices.append((-u, v))

    # All values share a denominator. At cut k the signed load is
    # twice the prefix sum minus the total sum.
    best = len(choices) * denominator
    for assignment in product(*choices):
        total = sum(assignment)
        prefix = worst = 0
        for value in assignment:
            prefix += value
            worst = max(worst, abs(2*prefix - total))
            if worst >= best:
                break
        else:
            best = worst
    score = Fraction(best, denominator)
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
