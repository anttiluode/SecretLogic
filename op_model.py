import sys
import torch
import numpy as np
from transformers import AutoModelForCausalLM
from op_data import train, dev, both, pairs, gains, assess, mrr, save, vocabulary
from pathlib import Path

root = Path(sys.argv[1])
tok, ids, words = vocabulary(root)


def enc(s):
    return tok.encode(s, add_special_tokens=False).ids


extra = {}


def prompts(xs, kind):
    prefix = extra.get(kind, "")
    if kind in ("live", "shuffle"):
        prefix = "\n".join(
            " " + x + " -> " + train[(i + int(kind == "shuffle")) % len(train)][1]
            for i, (x, y) in enumerate(train)
        )
    seq = [
        enc(
            "The opposite of " + x + " is"
            if kind == "direct"
            else prefix + "\n " + x + " ->"
        )
        for x in xs
    ]
    assert len(set(map(len, seq))) == 1
    if kind != "direct":
        assert all(
            t[-2:] == enc(" " + x + " ->") and len(t[-2:]) == 2 for x, t in zip(xs, seq)
        )
    return torch.tensor(seq, device="cuda")


blocks = [3, 7, 11, 15, 19, 23, 27, 31]
n = len(both(dev))
probes = "apple book water street piano chair planet garden".split()
model = AutoModelForCausalLM.from_pretrained(
    str(root / "text_encoder"),
    device_map={"": 0},
    dtype=torch.bfloat16,
    local_files_only=True,
    use_kernels=False,
).eval()
layers = model.model.layers
torch.set_grad_enabled(False)
bank = torch.tensor(ids, device="cuda")


def forward(x):
    return model(input_ids=x, use_cache=False, logits_to_keep=1).logits[:, -1].float()


def capture(kind):
    res = {}

    def hook(k):
        def read(mod, args, o):
            h = o[0] if isinstance(o, tuple) else o
            res[k] = h[:, -2:].float().mean(0)

        return read

    hooks = [layers[k].register_forward_hook(hook(k)) for k in blocks]
    try:
        forward(prompts(probes, kind))
    finally:
        for h in hooks:
            h.remove()
    return res


base = capture("bare")
vectors = {}
for kind in ("live", "shuffle"):
    ctx = capture(kind)
    vectors[kind] = {k: ctx[k] - base[k] for k in blocks}


def emb(w):
    return torch.nn.functional.normalize(
        model.model.embed_tokens.weight[enc(" " + w)[0]].float(), dim=0
    )


delta = torch.stack([emb(y) - emb(x) for x, y in train]).mean(0)


def predict(q, kind="bare", block=None, gain=1):
    def patch(mod, args, o):
        h = (o[0] if isinstance(o, tuple) else o).clone()
        if kind == "residual":
            v = h[:, -1].float()
            h[:, -1] = (v + gain * v.norm(dim=-1, keepdim=True) * delta).to(h.dtype)
        else:
            h[:, -2:] = (h[:, -2:].float() + gain * vectors[kind][block]).to(h.dtype)
        return (h,) + o[1:] if isinstance(o, tuple) else h

    handle = layers[block].register_forward_hook(patch) if block is not None else None
    try:
        scores = []
        raw = []
        for i in range(0, len(q), 16):
            tokens = prompts([w for w, _ in q[i : i + 16]], "bare" if handle else kind)
            s = forward(tokens)
            scores.append(s[:, bank].cpu().numpy())
            raw.extend(
                tok.decode([k], skip_special_tokens=False) for k in s.argmax(1).tolist()
            )
        return assess(np.concatenate(scores), q, words, raw)
    finally:
        if handle:
            handle.remove()


if __name__ == "__main__":
    grid = {}
    for method, gs in [("live", [0.5, 1, 1.5, 2]), ("residual", gains)]:
        choices = []
        for block in blocks:
            for g in gs:
                choices.append((block, g, mrr(predict(pairs[:n], method, block, g))))
            print(method, block, max(choices, key=lambda p: p[2]), flush=True)
        grid[method] = sorted(choices, key=lambda p: -p[2])
    save("op_selection", grid)
    k, g, _ = grid["live"][0]
    r, h, _ = grid["residual"][0]
    torch.save(vectors["live"][k].cpu().contiguous(), "op_vector.pt")
    data = {}
    for name, args in dict(
        signal=("live", k, g),
        negative=("live", k, -g),
        shuffled=("shuffle", k, g),
        residual=("residual", r, h),
        bare=("bare",),
        examples=("live",),
        direct=("direct",),
    ).items():
        data[name] = predict(pairs, *args)
        print(name, "complete", flush=True)
    save("op_context", dict(data=data, grid=grid))
