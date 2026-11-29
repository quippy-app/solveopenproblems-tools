"""Check a bilinear decomposition of the matrix product over F2 and count its terms."""

import json
import re
import sys
from itertools import product

SIDE = 7
MAX_BYTES = 14406
HEX = re.compile(rb"[0-9a-f]{1,13}")


def set_bits(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def verify(data, side=SIDE):
    lines = data.splitlines()
    if not 1 <= len(lines) <= side ** 3:
        raise ValueError("The submission has the wrong number of terms.")
    size = side * side
    terms = []
    for row in lines:
        tokens = row.split()
        if len(tokens) != 3:
            raise ValueError("Each term must specify three coefficient masks.")
        if any(HEX.fullmatch(token) is None for token in tokens):
            raise ValueError("Coefficient masks must be short lowercase hexadecimal integers.")
        left, right, output = (int(token, 16) for token in tokens)
        if not all(0 < mask < 1 << size for mask in (left, right, output)):
            raise ValueError("Every coefficient mask must be nonzero and fit the matrix.")
        terms.append((left, right, output))

    # For each pair of elementary input matrices, an integer bit mask
    # stores the output coefficients. In F2 those masks add by XOR.
    tensor = [0] * (size * size)
    for left, right, output in terms:
        for i, j in product(set_bits(left), set_bits(right)):
            tensor[i * size + j] ^= output
    for i, j, k in product(range(side), repeat=3):
        a = i * side + j
        b = j * side + k
        tensor[a * size + b] ^= 1 << (i * side + k)
    if any(tensor):
        raise ValueError("The terms do not sum to the matrix multiplication tensor over F2.")
    return len(terms)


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
