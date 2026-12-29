"""Exploratory baselines using the same single-token vocabulary as the original atlas."""

from bank import V, unit, words
import numpy as np
from pathlib import Path
import json


def vec(w):
    return V[words.index(w)]


def check(a, b, source, target):
    x = vec(source)
    u = vec(a)
    z = vec(b)
    c = u @ z
    v = unit(z - c * u)
    sn = v @ z
    p, q = x @ u, x @ v
    y = x + ((c - 1) * p - sn * q) * u + (sn * p + (c - 1) * q) * v

    # Matched angle tangent along the ordinary word analogy or just toward the donor endpoint.
    def step(d):
        r = x @ y
        return r * x + np.sqrt(1 - r * r) * unit(d - x * (x @ d))

    methods = {
        "unchanged": x,
        "rotation": y,
        "reverse": x + ((c - 1) * p + sn * q) * u + (-sn * p + (c - 1) * q) * v,
        "offset same angle": step(z - u),
        "endpoint same angle": step(z),
        "ordinary offset": unit(x + z - u),
    }
    out = {}
    for name, w in methods.items():
        scores = V @ w
        j = words.index(target)
        out[name] = dict(
            rank=int((scores > scores[j]).sum()) + 1,
            cosine=round(float(scores[j]), 6),
            degrees=round(float(np.degrees(np.arccos(np.clip(x @ w, -1, 1)))), 3),
        )
    return out


cases = [("old", "new", "ancient", "modern"), ("ancient", "modern", "old", "new")]
data = {" ".join(c): check(*c) for c in cases}
assert data["old new ancient modern"]["rotation"]["rank"] == 10
Path("text_controls.json").write_text(json.dumps(data, indent=2))
for k, v in data.items():
    print(k, {m: r["rank"] for m, r in v.items()})
