"""Post-hoc specificity check. Apply the same 20 cues to all seven mismatched vectors."""

from op_sense import M, query, rows, save
import op_sense as experiment

out = {}
for i in range(1, 8):
    name = f"shift{i}"
    M.extra[name] = "\n".join(
        " " + x + " -> " + M.train[(j + i) % 8][1] for j, (x, _) in enumerate(M.train)
    )
    experiment.v = M.capture(name)[19] - M.base[19]
    out[name] = [query(r["topic"], r["x"], True) for r in rows]
    print(
        name,
        sum(r["target"] == p["top"][0] for r, p in zip(rows, out[name])),
        [p["top"][0] for p in out[name][:2]],
        flush=True,
    )
save("sense_controls", out)
