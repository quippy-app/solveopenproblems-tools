"""Check an interval coloring for monochromatic three-term arithmetic progressions and score its length."""

import json
import sys

COLOR_COUNT = 17
MAX_LENGTH = 10860
MAX_BYTES = MAX_LENGTH + 1


def verify(data, color_count=COLOR_COUNT, max_length=MAX_LENGTH):
    # Using one byte per position makes the interval implicit and bounds
    # both the number of positions and the size of every bit mask.
    coloring = data.removesuffix(b"\n")
    if not 1 <= len(coloring) <= max_length:
        raise ValueError("The coloring has the wrong length.")
    alphabet = b"abcdefghijklmnopqrstuvwxyz"[:color_count]
    if any(color not in alphabet for color in coloring):
        raise ValueError("Use one line of letters from the stated color alphabet.")

    # A progression exists exactly when these three shifted masks overlap.
    for color in alphabet:
        mask = sum(1 << i for i, value in enumerate(coloring) if value == color)
        for step in range(1, (len(coloring) - 1) // 2 + 1):
            if mask & (mask >> step) & (mask >> (2 * step)):
                raise ValueError("Three equally spaced positions have the same color.")
    return len(coloring)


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
        result = {"valid": True, "score": score, "message": "The construction is valid."}
    print(json.dumps(result, separators=(",", ":")))


if __name__ == "__main__":
    main()
