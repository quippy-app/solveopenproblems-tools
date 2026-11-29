"""Check a self-avoiding HP lattice walk and count each nonbonded H–H contact once."""

import json
import sys

SEQUENCE = 'HPPPPPHPPPPHPHHPHHPPPPHPHHHPPPPHPHPHHHHPPPPPPPPPPPHPPHPPPHPHHPPPHHPPHPPHPHPHPPPPPPPPHPPPHHHHHHPPPHHPPHHHPPPHHPHHHHHPPPPPPPPPHPPPPHPHPPPP'
DIMENSION = 3
MAX_BYTES = len(SEQUENCE) + 1
SQUARE_MOVES = {ord('R'): (1, 0), ord('L'): (-1, 0), ord('F'): (0, 1), ord('B'): (0, -1)}
CUBIC_MOVES = {key: (*step, 0) for key, step in SQUARE_MOVES.items()}
CUBIC_MOVES.update({ord('U'): (0, 0, 1), ord('D'): (0, 0, -1)})


def add(point, step):
    return tuple(a + b for a, b in zip(point, step))


def energy(sequence, moves, dimension):
    directions = SQUARE_MOVES if dimension == 2 else CUBIC_MOVES
    position = (0,) * dimension
    placed = {position: 0}
    contacts = 0
    for index, move in enumerate(moves, start=1):
        step = directions.get(move)
        if step is None:
            raise ValueError("The walk contains an unknown move.")
        position = add(position, step)
        if position in placed:
            raise ValueError("The walk revisits a lattice site.")
        if sequence[index] == 'H':
            for offset in directions.values():
                neighbor = placed.get(add(position, offset))
                # Only already placed H residues count. Skip the preceding chain bond.
                if neighbor is not None and neighbor != index - 1 and sequence[neighbor] == 'H':
                    contacts += 1
        placed[position] = index
    return -contacts


def verify(data):
    if len(data) > MAX_BYTES:
        raise ValueError("The submission exceeds the byte limit.")
    if data.endswith(b'\r\n'):
        data = data[:-2]
    elif data.endswith(b'\n'):
        data = data[:-1]
    if len(data) != len(SEQUENCE) - 1:
        raise ValueError("Submit exactly one move per chain bond on a single line.")
    return energy(SEQUENCE, data, DIMENSION)


def main():
    try:
        score = verify(sys.stdin.buffer.read(MAX_BYTES + 1))
    except ValueError as error:
        result = {"valid": False, "score": None, "message": str(error)}
    else:
        result = {"valid": True, "score": score, "message": "The walk is self-avoiding."}
    print(json.dumps(result))


if __name__ == '__main__':
    main()
