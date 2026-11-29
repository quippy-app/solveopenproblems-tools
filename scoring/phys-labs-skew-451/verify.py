"""Check a fixed-length binary spin sequence and score its aperiodic LABS energy."""

import json
import sys

LENGTH = 451
MAX_BYTES = LENGTH + 2


def energy(spins):
    # Each lag counts exactly the pairs still inside the finite sequence.
    return sum(sum(left * right for left, right in zip(spins, spins[lag:])) ** 2
               for lag in range(1, len(spins)))


def verify(data):
    if len(data) > MAX_BYTES:
        raise ValueError("The submission exceeds the byte limit.")
    if data.endswith(b"\r\n"):
        data = data[:-2]
    elif data.endswith(b"\n"):
        data = data[:-1]
    if len(data) != LENGTH:
        raise ValueError(f"Submit exactly {LENGTH} bits on one line.")
    if any(bit not in b"01" for bit in data):
        raise ValueError("Each bit must be 0 or 1.")
    spins = [1 if bit == ord("1") else -1 for bit in data]
    # At distance k from the center, mirror spins agree for even k.
    center = LENGTH // 2
    if any(spins[center + k] != (-1) ** k * spins[center - k] for k in range(1, center + 1)):
        raise ValueError("The sequence does not satisfy skew-symmetry.")
    return energy(spins)


def main():
    try:
        score = verify(sys.stdin.buffer.read(MAX_BYTES + 1))
    except ValueError as error:
        result = {"valid": False, "score": None, "message": str(error)}
    else:
        result = {"valid": True, "score": score, "message": "The sequence is valid."}
    print(json.dumps(result))


if __name__ == "__main__":
    main()
