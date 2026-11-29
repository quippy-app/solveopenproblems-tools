"""Check distinct unordered representations of a positive integer as two cubes."""

import json
import re
import sys

MAX_BYTES = 2048
PAIR_COUNT = 10
SIGNED = False


def verify(data, count=PAIR_COUNT, signed=SIGNED):
    lines = data.strip().splitlines()
    if len(lines) != count:
        raise ValueError("Give exactly the requested number of cube pairs.")
    pairs = set()
    total = None
    pattern = rb"-?[0-9]{1,64}" if signed else rb"[0-9]{1,64}"
    for line in lines:
        tokens = line.split()
        if len(tokens) != 2 or any(not re.fullmatch(pattern, token) for token in tokens):
            raise ValueError("Each line must contain two base integers of at most 64 digits.")
        a, b = map(int, tokens)
        if not a or not b:
            raise ValueError("Each cube base must be nonzero.")
        pair = tuple(sorted((a, b)))
        if pair in pairs:
            raise ValueError("Cube pairs must be distinct even when their order is reversed.")
        pairs.add(pair)
        value = a ** 3 + b ** 3
        if value <= 0:
            raise ValueError("The common sum must be positive.")
        if total is not None and total != value:
            raise ValueError("All cube pairs must have the same sum.")
        total = value
    return total


def main():
    data = sys.stdin.buffer.read(MAX_BYTES + 1)
    try:
        if len(data) > MAX_BYTES:
            raise ValueError("The submission exceeds the byte limit.")
        if not data.isascii() or any(c < 32 and c not in (9, 10, 13) for c in data):
            raise ValueError("Use plain ASCII text.")
        score = verify(data)
    except ValueError as error:
        result = {"valid": False, "score": None, "message": str(error)}
    else:
        result = {"valid": True, "score": score, "message": "All pairs are distinct and share a common cube sum."}
    print(json.dumps(result))


if __name__ == "__main__":
    main()
