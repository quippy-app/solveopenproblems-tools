"""Check integer starts and machine choices, precedences, and overlap; score makespan."""

from collections import defaultdict
import json
from pathlib import Path
import sys


MAX_BYTES = 262144


class InvalidSubmission(ValueError):
    """The submission does not describe a feasible solution."""


def score(instance, rows):
    operations = instance["operations"]
    if len(rows) != len(operations):
        raise InvalidSubmission("Supply one row per operation.")
    starts, ends = [], []
    by_machine = defaultdict(list)
    # Rows are in operation ID order. Each option fixes duration and machine.
    for row, options in zip(rows, operations):
        tokens = row.split()
        if len(tokens) != 2 or any(len(t) > 12 or not t.isdigit() for t in tokens):
            raise InvalidSubmission("Write a nonnegative option and start time per row.")
        option, start = map(int, tokens)
        if option >= len(options):
            raise InvalidSubmission("An operation uses an unavailable option.")
        machine, duration = options[option]
        end = start + duration
        starts.append(start)
        ends.append(end)
        by_machine[machine].append((start, end))

    for before, after in instance["precedences"]:
        if ends[before] > starts[after]:
            raise InvalidSubmission("An operation starts before its predecessor finishes.")
    for intervals in by_machine.values():
        intervals.sort()
        # Intervals are half-open, so finishing and starting can coincide.
        if any(end > start for (_, end), (start, _) in zip(intervals, intervals[1:])):
            raise InvalidSubmission("Operations overlap on a machine.")
    return max(ends)


def main():
    data = sys.stdin.buffer.read(MAX_BYTES + 1)
    try:
        if len(data) > MAX_BYTES:
            raise InvalidSubmission("Submission exceeds the byte limit.")
        if not data.isascii() or any(c < 32 and c not in (9, 10, 13) for c in data):
            raise InvalidSubmission("Use plain ASCII text.")
        instance = json.loads(Path(__file__).with_name("instance.json").read_text())
        result = {"valid": True, "score": score(instance, data.splitlines()),
                  "message": "The schedule is feasible."}
    except InvalidSubmission as error:
        result = {"valid": False, "score": None, "message": str(error)}
    print(json.dumps(result))


if __name__ == "__main__":
    main()
