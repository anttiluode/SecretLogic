import json
import re
import sys
from pathlib import Path
import numpy as np
from tokenizers import Tokenizer

root = Path(sys.argv[1])
tok = Tokenizer.from_file(str(root / "tokenizer/tokenizer.json"))


def tensor(i, key):
    p = root / f"text_encoder/model-0000{i}-of-00002.safetensors"
    with p.open("rb") as f:
        n = int.from_bytes(f.read(8), "little")
        h = json.loads(f.read(n))[key]
    assert h["dtype"] == "BF16"
    return np.memmap(
        p, "uint16", "r", offset=8 + n + h["data_offsets"][0], shape=tuple(h["shape"])
    )


def fp(a):
    return (a.astype("uint32") << 16).view("float32")


E = tensor(1, "model.embed_tokens.weight")
g = fp(tensor(2, "model.norm.weight"))
pairs = sorted(
    (i, w[1:]) for w, i in tok.get_vocab().items() if re.fullmatch("Ġ[a-z]{3,12}", w)
)
ids, words = zip(*pairs)
U = fp(E[list(ids)]) * g
ref = U[:2000].mean(0)


def unit(x):
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


V = unit(U - ref)
result = {}
PathWords = set(Path("words.txt").read_text().split())
for w in dict.fromkeys(Path("words.txt").read_text().split()):
    tokens = tok.encode(" " + w, add_special_tokens=False).ids
    d = unit(fp(E[tokens]) * g - ref)
    scores = V @ (-unit(d.mean(0)))
    ix = np.argsort(-scores)
    result[w] = dict(
        tokens=tokens,
        negative=[[words[i], round(float(scores[i]), 4)] for i in ix[:8]],
        positive=[
            [words[i], round(float(-scores[i]), 4)]
            for i in ix[:-10:-1]
            if words[i] != w
        ][:8],
        ranks={words[i]: r + 1 for r, i in enumerate(ix) if words[i] in PathWords},
    )
Path("text.json").write_text(json.dumps(dict(count=len(words), rows=result), indent=1))
# Signed projections onto the sum and difference axes for each pair.
unitrows = {
    w: unit(unit(fp(E[r["tokens"]]) * g - ref).mean(0)) for w, r in result.items()
}
maps = []
for line in Path("pairs.txt").read_text().splitlines():
    a, b = line.split()
    left, right = unitrows[a], unitrows[b]
    x, y = unit(right - left), unit(right + left)

    def project(z):
        return [round(float(z @ x), 5), round(float(z @ y), 5)]

    def nearest(z):
        s = V @ unit(z)
        return [[words[i], round(float(s[i]), 4)] for i in np.argsort(-s)[:10]]

    maps.append(
        dict(
            a=a,
            b=b,
            angle=round(float(np.degrees(np.arccos(left @ right))), 2),
            points={w: project(z) for w, z in unitrows.items()},
            shared=nearest(y),
            contrast=nearest(x),
            reverse=nearest(-x),
        )
    )
Path("planes.json").write_text(json.dumps(maps, indent=1))
# Turn the source by the unique short rotation in another pair's plane.
# Outside that plane leave all components untouched.
held = []
for plane in maps:
    a, b = plane["a"], plane["b"]
    u, z = unitrows[a], unitrows[b]
    c = float(u @ z)
    v = unit(z - c * u)
    sn = float(v @ z)
    sources = np.stack([unitrows[q["a"]] for q in maps])
    p, q = (sources @ u)[:, None], (sources @ v)[:, None]
    turned = sources + ((c - 1) * p - sn * q) * u + (sn * p + (c - 1) * q) * v
    assert np.allclose(np.linalg.norm(turned, axis=1), 1, atol=1e-5)
    scores = turned @ V.T
    results = []
    for row, s, t in zip(scores, sources, maps):
        target = words.index(t["b"])
        ix = np.argpartition(-row, 8)[:8]
        results.append(
            dict(
                rank=int((row > row[target]).sum()) + 1,
                near=[words[k] for k in sorted(ix, key=lambda i: -row[i])],
                angle=round(
                    float(
                        np.degrees(np.arccos(np.clip(s @ turned[len(results)], -1, 1)))
                    ),
                    2,
                ),
            )
        )
    assert results[len(held)]["rank"] == 1
    held.append(results)
Path("transfer.json").write_text(json.dumps(held, indent=1))
