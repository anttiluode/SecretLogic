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
