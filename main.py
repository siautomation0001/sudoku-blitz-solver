#!/usr/bin/env python3
"""Fast 9x9 Sudoku batch solver.

Reads every *.in file in the input directory (MAKEFUN_INPUT_DIR, else /input)
and writes the solved grids to the matching *.out file in the output
directory (MAKEFUN_OUTPUT_DIR, else /output).

Algorithm: bitmask candidate sets, naked-single propagation on assignment,
then depth-first search over the cell with the fewest candidates (MRV).
"""
import os
import sys

FULL = 0x3FE  # bits 1..9

BOX = [((i // 9) // 3) * 3 + (i % 9) // 3 for i in range(81)]

PEERS = tuple(
    tuple(
        j
        for j in range(81)
        if j != i and (j // 9 == i // 9 or j % 9 == i % 9 or BOX[j] == BOX[i])
    )
    for i in range(81)
)


def assign(cand, i, bit):
    """Digit bit is fixed at cell i: strip it from every peer, cascading singles."""
    stack = [(i, bit)]
    while stack:
        j, b = stack.pop()
        for p in PEERS[j]:
            m = cand[p]
            if m & b:
                m ^= b
                if not m:
                    return False
                cand[p] = m
                if m & (m - 1) == 0:
                    stack.append((p, m))
    return True


def search(cand):
    """Depth-first search over the cell with the fewest candidates."""
    best = -1
    bestn = 10
    for i in range(81):
        m = cand[i]
        n = m.bit_count()
        if 1 < n < bestn:
            best = i
            bestn = n
            if n == 2:
                break
    if best < 0:
        return True
    m = cand[best]
    while m:
        b = m & -m
        m ^= b
        c2 = cand.copy()
        c2[best] = b
        if assign(c2, best, b) and search(c2):
            cand[:] = c2
            return True
    return False


def solve_one(s):
    cand = [0] * 81
    row = [0] * 9
    col = [0] * 9
    box = [0] * 9
    given = [False] * 81
    for i in range(81):
        ch = s[i]
        if ch != "." and ch != "0":
            d = ord(ch) - 48
            b = 1 << d
            cand[i] = b
            given[i] = True
            row[i // 9] |= b
            col[i % 9] |= b
            box[BOX[i]] |= b
    for i in range(81):
        if not given[i]:
            cand[i] = FULL & ~(row[i // 9] | col[i % 9] | box[BOX[i]])
    for i in range(81):
        if not given[i]:
            m = cand[i]
            if m and (m & (m - 1)) == 0:
                if not assign(cand, i, m):
                    raise ValueError("inconsistent puzzle")
    search(cand)
    return "".join(chr(48 + cand[i].bit_length() - 1) for i in range(81))


def solve_text(text):
    parts = text.split()
    t = int(parts[0])
    out = []
    for k in range(1, t + 1):
        out.append(solve_one(parts[k]))
    return "\n".join(out)


def main():
    inp = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    outp = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    sys.setrecursionlimit(10000)
    for name in os.listdir(inp):
        if not name.endswith(".in"):
            continue
        with open(os.path.join(inp, name), "r", encoding="utf-8") as fh:
            text = fh.read()
        answer = solve_text(text)
        with open(os.path.join(outp, name[: -len(".in")] + ".out"), "w", encoding="utf-8") as fh:
            fh.write(answer + "\n")


if __name__ == "__main__":
    main()
