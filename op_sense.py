"""Only after the GPU is free. Probe the original saved signal with topic cues."""

from pathlib import Path
import torch
import op_model as M
from op_data import save

v = torch.load("op_vector.pt", map_location="cuda", weights_only=True)
assert torch.allclose(v, M.vectors["live"][19], atol=0.01, rtol=0.01)


def query(topic, x, on):
    prompt = topic + "\n " + x + " ->"
    tokens = M.enc(prompt)
    assert tokens[-2:] == M.enc(" " + x + " ->")

    def patch(mod, args, o):
        h = (o[0] if isinstance(o, tuple) else o).clone()
        h[:, -2:] = (h[:, -2:].float() + 1.5 * v).to(h.dtype)
        return (h,) + o[1:] if isinstance(o, tuple) else h

    handle = M.layers[19].register_forward_hook(patch) if on else None
    try:
        s = M.forward(torch.tensor([tokens], device="cuda"))[0]
    finally:
        if handle:
            handle.remove()
    raw = M.tok.decode([int(s.argmax())], skip_special_tokens=False)
    scores = s[M.bank].cpu().numpy()
    scores[M.words.index(x)] = -float("inf")
    return dict(raw=raw, top=[M.words[i] for i in (-scores).argsort(kind="stable")[:5]])


rows = []
for line in Path("op_senses.tsv").read_text().splitlines():
    x, a, b, c, d = line.split()
    for topic, target in [(a, b), (c, d)]:
        rows.append(
            dict(
                x=x,
                topic=topic,
                target=target,
                base=query(topic, x, False),
                signal=query(topic, x, True),
            )
        )
save("sense_results", rows)
print(
    "20 cues",
    [(k, sum(r[k]["top"][0] == r["target"] for r in rows)) for k in ("base", "signal")],
)
