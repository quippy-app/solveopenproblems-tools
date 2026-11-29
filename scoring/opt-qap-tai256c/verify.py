"""Check a facility assignment and score the exact quadratic assignment cost."""

import json
from pathlib import Path
import sys


MAX_BYTES = 8192


class InvalidSubmission(ValueError):
    """The submission does not describe a feasible solution."""


def score(flows, distances, tokens):
    size = len(flows)
    if len(tokens) != size:
        raise InvalidSubmission("Supply one location per facility.")
    if any(len(t) > 4 or not t.isdigit() for t in tokens):
        raise InvalidSubmission("Write decimal location indices.")
    locations = [int(token) - 1 for token in tokens]
    if any(not 0 <= location < size for location in locations):
        raise InvalidSubmission("A location index is out of range.")
    if len(set(locations)) != size:
        raise InvalidSubmission("A location index is repeated.")

    # QAPLIB scores all ordered facility pairs using the two published matrices.
    return sum(flows[i][j] * distances[left][right]
               for i, left in enumerate(locations) for j, right in enumerate(locations))


def main():
    data = sys.stdin.buffer.read(MAX_BYTES + 1)
    try:
        if len(data) > MAX_BYTES:
            raise InvalidSubmission("Submission exceeds the byte limit.")
        if not data.isascii() or any(c < 32 and c not in (9, 10, 13) for c in data):
            raise InvalidSubmission("Use plain ASCII text.")
        instance = json.loads(Path(__file__).with_name("instance.json").read_text())
        result = {"valid": True, "score": score(instance["flows"], instance["distances"], data.split()),
                  "message": "The assignment is feasible."}
    except InvalidSubmission as error:
        result = {"valid": False, "score": None, "message": str(error)}
    print(json.dumps(result))


if __name__ == "__main__":
    main()
