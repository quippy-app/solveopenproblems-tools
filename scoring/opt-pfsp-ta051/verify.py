"""Check a job permutation and score its earliest flow-shop makespan."""

import json
from pathlib import Path
import sys


MAX_BYTES = 8192


class InvalidSubmission(ValueError):
    """The submission does not describe a feasible solution."""


def score(durations, tokens):
    jobs = len(durations)
    if len(tokens) != jobs:
        raise InvalidSubmission("Supply one index per job.")
    if any(len(t) > 4 or not t.isdigit() for t in tokens):
        raise InvalidSubmission("Write decimal job indices.")
    permutation = list(map(int, tokens))
    if any(not 1 <= job <= jobs for job in permutation):
        raise InvalidSubmission("A job index is out of range.")
    if len(set(permutation)) != jobs:
        raise InvalidSubmission("A job index is repeated.")

    # Each operation waits for the preceding job on this machine and the
    # preceding machine for this job. Starting immediately minimizes makespan.
    machine_finish = [0] * len(durations[0])
    for job in permutation:
        job_finish = 0
        for machine, duration in enumerate(durations[job - 1]):
            job_finish = max(job_finish, machine_finish[machine]) + duration
            machine_finish[machine] = job_finish
    return machine_finish[-1]


def main():
    data = sys.stdin.buffer.read(MAX_BYTES + 1)
    try:
        if len(data) > MAX_BYTES:
            raise InvalidSubmission("Submission exceeds the byte limit.")
        if not data.isascii() or any(c < 32 and c not in (9, 10, 13) for c in data):
            raise InvalidSubmission("Use plain ASCII text.")
        durations = json.loads(Path(__file__).with_name("instance.json").read_text())["durations"]
        result = {"valid": True, "score": score(durations, data.split()),
                  "message": "The permutation is valid."}
    except InvalidSubmission as error:
        result = {"valid": False, "score": None, "message": str(error)}
    print(json.dumps(result))


if __name__ == "__main__":
    main()
