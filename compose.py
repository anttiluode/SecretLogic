"""Use the original block and gain for all tasks. Keep the source token eligible."""

import op_model as M
from compose_set import donors, cases, extra
from op_data import save
import torch

ops = {}
for name, examples in donors.items():
    M.extra[name] = "\n".join(" " + x + " -> " + y for x, y in examples)
    ops[name] = M.capture(name)[19] - M.base[19]
assert torch.allclose(ops["Opposite"], M.vectors["live"][19])


def run(w, v):
    def patch(mod, args, o):
        h = (o[0] if isinstance(o, tuple) else o).clone()
        h[:, -2:] = (h[:, -2:].float() + 1.5 * v).to(h.dtype)
        return (h,) + o[1:] if isinstance(o, tuple) else h

    handle = M.layers[19].register_forward_hook(patch) if v is not None else None
    try:
        out = []
        for i in range(0, len(w), 12):
            t = M.prompts(w[i : i + 12], "bare")
            scores = M.forward(t)
            raw = scores.argmax(-1).tolist()
            for row, token in zip(scores[:, M.bank].cpu().numpy(), raw):
                top = [M.words[j] for j in (-row).argsort(kind="stable")[:3]]
                out.append(
                    dict(
                        first=top[0],
                        top=top,
                        raw=M.tok.decode([token], skip_special_tokens=False),
                    )
                )
        return out
    finally:
        if handle:
            handle.remove()


out = {}
for name, rows in cases.items():
    a, b = name.split(" + ")
    x = [r[0] for r in rows]
    A, B = ops[a], ops[b]
    p, q = run(x, A), run(x, B)
    results = dict(
        first=p,
        reverseFirst=q,
        chain=run([r["first"] for r in p], B),
        reverse=run([r["first"] for r in q], A),
        sum=run(x, A + B),
        half=run(x, (A + B) / 2),
        bare=run(x, None),
    )
    out[name] = [
        dict(x=w, a=u, b=v, y=t, **{k: r[i] for k, r in results.items()})
        for i, (w, u, v, t) in enumerate(rows)
    ]
    print(name, flush=True)
more = {
    k: [
        dict(x=r[0], key=r[1] if len(r) > 1 else None, **p)
        for r, p in zip(rows, run([a[0] for a in rows], ops[k]))
    ]
    for k, rows in extra.items()
}
save("composition", dict(tasks=out, more=more, examples=donors))
