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
