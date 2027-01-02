"""Round the corner: python3 problems/room_l.py "0 0, 1.5 0.25, ..." prints the area of the smallest triangle that counts.

The room is the square from (0, 0) to (2, 2) without its upper right quarter. Twelve points, at most six decimals, the walls
belong to the room. Three points count when all three see each other, which means that no line between two of them passes
through the missing quarter (touching its corner is allowed). The score is exact: no rounding before the last step.
"""
import re
import sys
from fractions import Fraction
from itertools import combinations


def read(text):
    if not re.fullmatch(r"[0-9. ,;\n]+", text):
        raise ValueError("only numbers like 0.25, spaces and commas")
    points = [tuple(Fraction(x) for x in p.split()) for p in text.replace(";", ",").strip(" ,\n").split(",")]
    if len(points) != 12 or any(len(p) != 2 for p in points):
        raise ValueError(f"twelve points, each \"x y\", with commas between them; I read {len(points)}")
    for x, y in points:
        if x > 2 or y > 2 or (x > 1 and y > 1):
            raise ValueError(f"({float(x)}, {float(y)}) is outside the room")
        if 10**6 % x.denominator or 10**6 % y.denominator:
            raise ValueError("at most six decimals")
    return points


def sees(a, b):
    (ax, ay), (bx, by) = sorted((a, b))
    if bx <= 1 or max(ay, by) <= 1:
        return True                     # both in the same arm
    return ay * (bx - 1) + by * (1 - ax) <= bx - ax      # the line is not above the corner where x is 1


def score(text):
    return min(abs((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])) / 2
               for a, b, c in combinations(read(text), 3) if sees(a, b) and sees(b, c) and sees(a, c))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    try:
        print(f"{float(score(sys.argv[1])):.9f}")
    except ValueError as e:
        sys.exit(f"not valid: {e}")
