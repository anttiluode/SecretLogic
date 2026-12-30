"""Follow-up controls from OP_AUDIT.md, run by Claude after Astra's session ended.
py -3.13 op_audit.py <FLUX.2-klein snapshot>
Same block (19) and gain (1.5) as the selected shared signal. Every vector is extracted exactly as in op_model.py:
mean change in the final two residual positions over the eight probe nouns, caused by a prefix of eight lines."""
import json, sys
import numpy as np, torch
import op_model as M
from op_data import train, test, both, mrr

BLOCK, GAIN = 19, 1.5
q = both(test)
unrelated = [("apple", "river"), ("book", "candle"), ("chair", "mountain"), ("piano", "garden"),
             ("street", "violin"), ("planet", "spoon"), ("window", "horse"), ("bottle", "forest")]


def prefix(rows):
    return "\n".join(" " + x + " -> " + y for x, y in rows)


kinds = {}
for k in range(1, 8):                                   # all seven nonidentity cyclic shifts of the answers
    kinds[f"shift{k}"] = prefix([(x, train[(i + k) % len(train)][1]) for i, (x, y) in enumerate(train)])
kinds["copy"] = prefix([(x, x) for x, y in train])
kinds["unrelated"] = prefix(unrelated)
for name, p in kinds.items():
    M.extra[name] = p
    ctx = M.capture(name)
    M.vectors[name] = {b: ctx[b] - M.base[b] for b in M.blocks}
shifts = [f"shift{k}" for k in range(1, 8)]
M.vectors["true_minus_mismatch"] = {b: M.vectors["live"][b] - torch.stack([M.vectors[s][b] for s in shifts]).mean(0)
                                    for b in M.blocks}
M.vectors["mismatch_mean"] = {b: torch.stack([M.vectors[s][b] for s in shifts]).mean(0) for b in M.blocks}

res = {}
for name in ["live"] + shifts + ["mismatch_mean", "copy", "unrelated", "true_minus_mismatch"]:
    out = M.predict(q, name, BLOCK, GAIN)
    hits = sum(r["rank"] == 1 for r in out.values())
    raw = sum(out[x]["raw"] == " " + y for x, y in q)
    res[name] = dict(first=hits, top5=sum(r["rank"] <= 5 for r in out.values()), mrr=mrr(out), raw_first=raw,
                     norm=float(M.vectors[name][BLOCK].norm()), per_query={x: out[x] for x, y in q})
    print(f"{name:20s} first {hits:3d}/138  top5 {res[name]['top5']:3d}  MRR {res[name]['mrr']:.3f}  raw {raw:3d}  "
          f"|v| {res[name]['norm']:.1f}", flush=True)
# the difference vector is smaller than the others; also score it rescaled to the true signal's norm
v = M.vectors["true_minus_mismatch"]
scale = (M.vectors["live"][BLOCK].norm() / v[BLOCK].norm()).item()
M.vectors["tmm_rescaled"] = {b: v[b] * scale for b in M.blocks}
out = M.predict(q, "tmm_rescaled", BLOCK, GAIN)
res["tmm_rescaled"] = dict(first=sum(r["rank"] == 1 for r in out.values()), top5=sum(r["rank"] <= 5 for r in out.values()),
                           mrr=mrr(out), raw_first=sum(out[x]["raw"] == " " + y for x, y in q), scale=scale,
                           per_query={x: out[x] for x, y in q})
print(f"{'tmm_rescaled':20s} first {res['tmm_rescaled']['first']:3d}/138  MRR {res['tmm_rescaled']['mrr']:.3f}  x{scale:.2f}")
json.dump(res, open("op_audit.json", "w"), indent=1)
