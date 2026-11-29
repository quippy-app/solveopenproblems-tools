"""Check a proper factor of the published residual cofactor of Fermat number F14."""

import json
import sys

MAX_BYTES = 2500
F14 = (1 << (1 << 14)) + 1
KNOWN_FACTOR = 116928085873074369829035993834596371340386703423373313
COFACTOR = F14 // KNOWN_FACTOR


def verify(data, cofactor=COFACTOR):
    token = data.strip()
    if not token.isdigit() or len(token) > 2441:
        raise ValueError("Give one unsigned decimal divisor of at most 2441 digits.")
    divisor = int(token)
    if not 1 < divisor or divisor * divisor > cofactor:
        raise ValueError("The divisor must be between two and the square root of the cofactor.")
    if cofactor % divisor:
        raise ValueError("The submitted number does not divide the cofactor.")
    return 0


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
        result = {"valid": True, "score": score, "message": "The submitted divisor splits the Fermat cofactor."}
    print(json.dumps(result))


if __name__ == "__main__":
    main()
