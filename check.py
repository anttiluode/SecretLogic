import json
import numpy as np
from pathlib import Path

data = json.loads(Path("text.json").read_text())
N = data["count"]
rows = data["rows"]
pairs = [s.split() for s in Path("pairs.txt").read_text().splitlines() if s]


def rank(a, b):
    return N + 1 - rows[a]["ranks"][b]


M = np.array([[rank(a, b) for _, b in pairs] for a, _ in pairs])
print(len(M), np.median(M.diagonal()), np.median(M[~np.eye(len(M), dtype=bool)]))
print([(a, b, rank(a, b)) for a, b in pairs])
print((M.diagonal() <= 238).sum())
turns = json.loads(Path("transfer.json").read_text())
after = np.array([[r["rank"] for r in row] for row in turns])
other = ~np.eye(len(M), dtype=bool)
delta = (after - M.diagonal())[other]
print(
    "Improved, tied, worse:", (delta < 0).sum(), (delta == 0).sum(), (delta > 0).sum()
)
assert np.all(after.diagonal() == 1)
assert (len(rows), N, len(pairs)) == (103, 23789, 27)
assert (M.diagonal() <= N * 0.01).sum() == 26
assert np.median(M.diagonal()) == 14 and np.median(M[other]) == 2939
assert rank("ancient", "modern") == 23 and after[7, 0] == 10
assert (after[1:, 0] < 23).sum() == 1
assert all(1 <= x <= N for x in after.flatten())
