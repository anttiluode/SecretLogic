"""Calibrate individual tasks, then reuse the existing panel without changing the keys."""

import op_model as M
from compose_set import donors, cases, extra
from compose_dev import dev
from op_data import save

grids = {}
chosen = {}
for name, examples in donors.items():
    M.extra[name] = "\n".join(" " + x + " -> " + y for x, y in examples)
    ctx = M.capture(name)
    M.vectors[name] = {k: ctx[k] - M.base[k] for k in M.blocks}


def run(w, kind, k, g=1.5, live=False):
    def patch(mod, args, o):
        h = (o[0] if isinstance(o, tuple) else o).clone()
        h[:, -2:] = (h[:, -2:].float() + g * M.vectors[kind][k]).to(h.dtype)
        return (h,) + o[1:] if isinstance(o, tuple) else h

    handle = None if live else M.layers[k].register_forward_hook(patch)
    try:
        s = M.forward(M.prompts(w, kind if live else "bare"))
        return s[:, M.bank].cpu().numpy()
    finally:
        if handle:
            handle.remove()


for name, rows in dev.items():
    xs = [a for a, b in rows]
    ranks = []
    for k in M.blocks:
        for g in [0.5, 1, 1.5, 2]:
            scores = run(xs, name, k, g)
            rr = [
                1 / (1 + int((v > v[M.words.index(b)]).sum()))
                for v, (_, b) in zip(scores, rows)
            ]
            ranks.append([k, g, sum(rr) / len(rr)])
    grids[name] = sorted(ranks, key=lambda x: -x[2])
    chosen[name] = grids[name][0][:2]
    print(name, chosen[name], flush=True)


def predict(xs, name, live):
    scores = run(xs, name, *chosen.get(name, [19, 1.5]), live=live)
    return [M.words[(-v).argsort(kind="stable")[0]] for v in scores]


data = {}
for live in (False, True):
    results = {}
    for name, rows in cases.items():
        a, b = name.split(" + ")
        xs = [r[0] for r in rows]
        p, q = predict(xs, a, live), predict(xs, b, live)
        F, R = predict(p, b, live), predict(q, a, live)
        results[name] = [
            dict(first=i, reverseFirst=j, chain=f, reverse=r)
            for i, j, f, r in zip(p, q, F, R)
        ]
    for name, rows in extra.items():
        results[name] = predict([r[0] for r in rows], name, live)
    data["live" if live else "tuned"] = results
save("compose_followup", dict(grid=grids, chosen=chosen, data=data))
