"""Check a binary part label for each vertex and sum the signed crossing weights."""

import json
from pathlib import Path
import sys


MAX_BYTES = 32768


class InvalidSubmission(ValueError):
    """The submission does not describe a feasible solution."""


def score(vertices, edges, bits):
    if len(bits) != vertices:
        raise InvalidSubmission("Supply one bit per vertex.")
    if any(bit not in b"01" for bit in bits):
        raise InvalidSubmission("Part labels must be 0 or 1.")
    return sum(weight for left, right, weight in edges if bits[left - 1] != bits[right - 1])


def main():
    data = sys.stdin.buffer.read(MAX_BYTES + 1)
    try:
        if len(data) > MAX_BYTES:
            raise InvalidSubmission("Submission exceeds the byte limit.")
        if not data.isascii() or any(c < 32 and c not in (9, 10, 13) for c in data):
            raise InvalidSubmission("Use plain ASCII text.")
        graph = json.loads(Path(__file__).with_name("instance.json").read_text())
        result = {"valid": True, "score": score(graph["vertices"], graph["edges"], data.strip()),
                  "message": "The cut is valid."}
    except InvalidSubmission as error:
        result = {"valid": False, "score": None, "message": str(error)}
    print(json.dumps(result))


if __name__ == "__main__":
    main()
