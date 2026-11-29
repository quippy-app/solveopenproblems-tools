"""Check an interval coloring for monochromatic sums and score its length."""

import json
import sys

COLOR_COUNT = 8
MAX_LENGTH = 16116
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

    # Bit i represents integer i + 1. Shifting by x aligns each possible
    # second summand y with x + y. Try every possible smaller summand x.
    masks = {color: 0 for color in alphabet}
    for i, color in enumerate(coloring):
        masks[color] |= 1 << i
    for x, color in enumerate(coloring[:len(coloring) // 2], 1):
        mask = masks[color]
        if (mask << x) & mask:
            raise ValueError("A same-color sum x + y = z occurs.")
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
