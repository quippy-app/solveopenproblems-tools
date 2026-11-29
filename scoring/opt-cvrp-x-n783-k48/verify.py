"""Check depot routes, visit coverage, capacity, and exact TSPLIB EUC_2D distance."""

import json
from math import isqrt
from pathlib import Path
import sys


MAX_BYTES = 16384


class InvalidSubmission(ValueError):
    """The submission does not describe a feasible set of tours."""


def distance(left, right):
    squared = (left[0] - right[0]) ** 2 + (left[1] - right[1]) ** 2
    floor = isqrt(squared)
    # The midpoint squared is floor² + floor + 1/4. Squared distances are integers.
    return floor + (squared > floor * (floor + 1))


def score(instance, rows):
    nodes = instance["nodes"]
    capacity = instance["capacity"]
    if not 1 <= len(rows) < len(nodes):
        raise InvalidSubmission("Supply one nonempty row per route.")
    visited = bytearray(len(nodes))
    seen = 0
    total = 0
    for row in rows:
        customers = row.split()
        if not customers:
            raise InvalidSubmission("A route is empty.")
        previous = 0
        load = 0
        for token in customers:
            if len(token) > 4 or not token.isdigit():
                raise InvalidSubmission("Write decimal customer IDs.")
            index = int(token) - 1
            if not 1 <= index < len(nodes):
                raise InvalidSubmission("A customer ID is out of range or is the depot.")
            if visited[index]:
                raise InvalidSubmission("A customer appears more than once.")
            visited[index] = 1
            seen += 1
            load += nodes[index][2]
            if load > capacity:
                raise InvalidSubmission("A route exceeds vehicle capacity.")
            total += distance(nodes[previous], nodes[index])
            previous = index
        total += distance(nodes[previous], nodes[0])
    if seen != len(nodes) - 1:
        raise InvalidSubmission("One or more customers are missing.")
    return total


def main():
    data = sys.stdin.buffer.read(MAX_BYTES + 1)
    try:
        if len(data) > MAX_BYTES:
            raise InvalidSubmission("Submission exceeds the byte limit.")
        if not data.isascii() or any(c < 32 and c not in (9, 10, 13) for c in data):
            raise InvalidSubmission("Use plain ASCII text.")
        instance = json.loads(Path(__file__).with_name("instance.json").read_text())
        result = {"valid": True, "score": score(instance, data.splitlines()),
                  "message": "The routes are feasible."}
    except InvalidSubmission as error:
        result = {"valid": False, "score": None, "message": str(error)}
    print(json.dumps(result))


if __name__ == "__main__":
    main()
