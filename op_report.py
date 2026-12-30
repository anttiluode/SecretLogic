"""One source of truth for the decision, viewer and tables."""

import json
import base64
from pathlib import Path
from statistics import mean
from PIL import Image
from op_data import both, groups, test


def load(n):
    return json.loads(Path("op_" + n + ".json").read_text())


d = load("static")
ctx = load("context")
data = {**d["data"], **ctx["data"]}
grid = {**d["grid"], **ctx["grid"]}
labels = dict(
    signal="Shared signal",
    mirror="Reflection",
    mean="Mean offset",
    nearestOffset="Nearest offset",
    residual="Residual offset",
    neighbor="Nearest neighbor",
    negate="Negation",
    bare="Bare arrow",
    negative="Reverse signal",
    shuffled="Shuffled examples",
    examples="Live examples",
    direct="Direct question",
)
families = dict(list(groups.items())[2:])
assert len(test) == 69 and len(families) == 10 and set(labels) == set(data)


def summary(k, subset):
    r = data[k]
    q = both(subset)
    ranks = [r[x]["rank"] for x, y in q]
    assert all(1 <= n < 23789 for n in ranks)
    assert all((r[x]["top"][0] == y) == (r[x]["rank"] == 1) for x, y in q)
    return dict(
        n=len(q),
        hits=ranks.count(1),
        five=sum(n <= 5 for n in ranks),
        mrr=mean(1 / n for n in ranks),
        cycles=sum(r[x]["rank"] == r[y]["rank"] == 1 for x, y in subset),
        raw=sum(r[x]["raw"] == " " + y for x, y in q) if "raw" in r[q[0][0]] else None,
    )


overall = {k: summary(k, test) for k in labels}
by = {f: {k: summary(k, subset) for k in labels} for f, subset in families.items()}
arithmetic = ["mean", "nearestOffset", "residual"]
best = max(arithmetic, key=lambda k: overall[k]["hits"])
wins = sum(r["signal"]["hits"] > r[best]["hits"] for r in by.values())
checks = {
    k: all(overall["signal"][metric] > overall[k][metric] for metric in ["hits", "mrr"])
    for k in arithmetic + ["neighbor", "bare", "shuffled"]
}
passed = all(checks.values()) and wins >= 7
selected = {k: v[0] for k, v in grid.items()}
print(overall, selected, best, wins, checks, passed)
out = [
    "# Opposite retrieval on unseen pairs",
    "",
    ("**Pass**" if passed else "**Miss**")
    + " under [the frozen criteria](OPPOSITE_PLAN.md) at cab4116. 69 test pairs, 138 directed questions. Each query has one scored answer.",
    "",
    "| Method | First | Top 5 | MRR | Both ways / 69 | Raw first |",
    "|---|---:|---:|---:|---:|---:|",
]
for k, r in overall.items():
    raw = r["raw"] if r["raw"] is not None else "n/a"
    out.append(
        f"|{labels[k]}|{r['hits']}|{r['five']}|{r['mrr']:.4f}|{r['cycles']}|{raw}|"
    )
out += [
    "",
    f"Strongest arithmetic by first-place count was {labels[best]}. The shared signal won {wins}/10 families against it. Strictly higher first-place count and MRR required against all six planned comparisons.",
    "",
    "| Group | Questions | Signal | Best overall arithmetic | Shuffled | Bare | Live examples | Direct |",
    "|---|---:|---:|---:|---:|---:|---:|---:|",
]
for f, r in by.items():
    out.append(
        "|"
        + f
        + "|"
        + str(r["signal"]["n"])
        + "|"
        + "|".join(
            str(r[k]["hits"])
            for k in ["signal", best, "shuffled", "bare", "examples", "direct"]
        )
        + "|"
    )
out += [
    "",
    "## Development selection",
    "",
    "Settings are chosen by development MRR only. Indices start at zero.",
    "",
]
for k, p in selected.items():
    out.append(
        f"- {k}: "
        + (f"block {p[0]}, " if len(p) == 3 else "")
        + f"gain {p[-2]}, MRR {p[-1]:.4f}"
    )
out += [
    "",
    "## Interpretation",
    "",
    "Raw first is exact, including the leading space, before removing the source, punctuation or any other token. The remaining columns use the 23,789-token candidate bank with the input removed. MRR averages reciprocal ranks. Both ways requires both directions correct at rank one. The benchmark is small and intentionally varied. A plausible alternative such as a different sense of a word is still scored as a miss.",
    "",
    "The full model processes a bare arrow query using the identical two-position residual addition for every word. Development labels select strength and depth. The operator is an activation intervention inside a pretrained network. It does not generate an opposite by applying an arithmetic rule to an isolated embedding. Only the live examples and direct question conditions see demonstrations or a task instruction during test inference.",
    "",
    "## Every held-out prediction",
    "",
    "| Group | Source | Answer | Shared signal | Rank | Arithmetic | Reflection | Shuffled | Direct |",
    "|---|---|---|---|---:|---|---|---|---|",
]
for f, rows in families.items():
    for x, y in both(rows):
        out.append(
            "|"
            + f
            + "|"
            + x
            + "|"
            + y
            + "|"
            + data["signal"][x]["top"][0]
            + "|"
            + str(data["signal"][x]["rank"])
            + "|"
            + "|".join(
                data[k][x]["top"][0] for k in [best, "mirror", "shuffled", "direct"]
            )
            + "|"
        )
Path("OPPOSITE_RESULTS.md").write_text("\n".join(out) + "\n", encoding="utf8")
if Path("op_gallery.json").exists():
    gallery = load("gallery")
    assert gallery["best"] == best
    from op_extra import extra

    audit, senses = extra()
    payload = dict(
        audit=audit,
        senses=senses,
        data=data,
        grid=grid,
        groups=groups,
        labels=labels,
        overall=overall,
        by=by,
        best=best,
        wins=wins,
        checks=checks,
        passed=passed,
        gallery=gallery["rows"],
    )
    js = "const O=" + json.dumps(payload, separators=(",", ":")) + ";"
    Path("op_data.js").write_text(js)
    media = {}
    for row in gallery["rows"]:
        for name in ["source", "arithmetic", "signal", "reference"]:
            p = row[name][1]
            with Image.open(p) as im:
                assert im.size == (512, 512)
                im.verify()
            media[p] = (
                "data:image/jpeg;base64,"
                + base64.b64encode(Path(p).read_bytes()).decode()
            )
    doc = Path("opposite.html").read_text(encoding="utf8")
    doc = doc.replace(
        '<script src="op_data.js"></script>',
        "<script>" + js + "const media=" + json.dumps(media) + "</script>",
    )
    doc = doc.replace(
        '<script src="opposite.js"></script>',
        "<script>" + Path("opposite.js").read_text(encoding="utf8") + "</script>",
    )
    Path("../OppositeLab.html").write_text(doc, encoding="utf8")
