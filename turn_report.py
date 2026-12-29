"""Verify the frozen design, calculate the decision, and build the offline viewer."""

import json
import base64
from pathlib import Path
from statistics import mean
from PIL import Image

labels = {
    "ancient": "Unchanged",
    "old-new": "Old → new",
    "new-old": "New → old",
    "cold-warm": "Cold → warm",
    "dark-bright": "Dark → bright",
    "modern": "Explicit modern",
}
objects = ["lighthouse", "bridge", "house"]
cases = [f"{o}_{s}" for s in [11, 37, 83] for o in objects]
data = json.loads(Path("turn_scores.json").read_text())
angles = json.loads(Path("angles.json").read_text())
assert set(data) == {c + "_" + m for c in cases for m in labels}


def row(c, m):
    return data[c + "_" + m]


def margin(c, m):
    r = row(c, m)
    return 1000 * (r["modern"] - r["ancient"])


def recognized(c, m):
    return max(objects, key=row(c, m).get) == c.split("_")[0]


def wins(m, b):
    return sum(margin(c, m) > margin(c, b) for c in cases)


def avg(m):
    return mean(margin(c, m) for c in cases)


def count(m):
    return sum(recognized(c, m) for c in cases)


f = "old-new"
tests = [
    ("Forward over unchanged", wins(f, "ancient"), 7),
    ("Forward over reverse", wins(f, "new-old"), 7),
    (
        "Forward over both unrelated means",
        sum(avg(f) > avg(m) for m in ["cold-warm", "dark-bright"]),
        2,
    ),
    ("Modern over unchanged", wins("modern", "ancient"), 7),
    ("Object retained on forward", count(f), 7),
]
passed = all(k >= need for _, k, need in tests)
out = [
    "# A borrowed turn in FLUX",
    "",
    "**"
    + ("Pass" if passed else "Miss")
    + "** under the [pre-render plan](TURN_PLAN.md), commit f99b406. All nine cases included.",
    "",
    "| Check | Observed | Required |",
    "|---|---:|---:|",
]
for title, k, threshold in tests:
    out.append(f"|{title}|{k}|{threshold}|")
out += [
    "",
    "## Measured effects",
    "",
    "Each score is 1,000 times the SigLIP cosine with “a photograph of modern” minus that with “a photograph of ancient”. A higher score can reflect loss of ancient features. The three-way object check cannot certify the object is present.",
    "",
    "| Condition | Mean | Change vs unchanged | Wins vs unchanged | Object wins |",
    "|---|---:|---:|---:|---:|",
]
for m in labels:
    out.append(
        f"|{labels[m]}|{avg(m):+.2f}|{avg(m) - avg('ancient'):+.2f}|{wins(m, 'ancient') if m != 'ancient' else '—'}|{count(m)}|"
    )
out += [
    "",
    "| Case | " + " | ".join(labels.values()) + " |",
    "|---|" + "---:|" * len(labels),
]
for c in cases:
    out.append("|" + c + "|" + "|".join(f"{margin(c, m):+.2f}" for m in labels) + "|")
out += [
    "",
    "## What moved",
    "",
    "Subtract the block-8 state of “thing”, then turn the ancient vector in the plane defined by the donor pair. Leave everything outside that plane intact. Restore the origin. Modern is only used as a comparator. The vocabulary experiment used a different representation.",
    "",
    f"Before intervention, the ancient-to-modern angle is {angles['base_angle']:.3f}°.",
    "",
    "| Donor | Donor turn | Movement of ancient | Remaining angle to modern |",
    "|---|---:|---:|---:|",
]
for k, v in angles.items():
    if k != "base_angle":
        out.append(
            f"|{labels[k]}|{v['turn']:.3f}°|{v['movement']:.3f}°|{v['modern_angle']:.3f}°|"
        )
out += [
    "",
    "Small exploratory panel with repeated subjects and seeds. The unrelated rotations differ in displacement. Scores are descriptive, with no attempt to infer generality from nine correlated cases.",
    "",
    "To reproduce, use the [same environment](README.md) and run turn.py and turn_score.py with the path to PaintBySlidingConcepts2 as their first argument, followed by python turn_report.py. Rendering skips existing files.",
]
if Path("matched_scores.json").exists():
    extra = json.loads(Path("matched_scores.json").read_text())
    assert set(extra) == {c + "_" + m for c in cases for m in ["offset", "endpoint"]}
    data.update(extra)
    angles.update(json.loads(Path("matched_angles.json").read_text()))
    labels.update({"offset": "New minus old", "endpoint": "Toward new"})
    out += [
        "",
        "## Exploratory follow-up",
        "",
        "Added after viewing the first bridge. These controls reuse the same images as comparators. They share the original turn’s radius and angular displacement. See [the design](FOLLOWUP.md). The last column counts strict forward wins against each alternative.",
        "",
        "|Method|Mean score|Change vs unchanged|Object wins|Movement|Angle to modern|Forward wins|",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for m in ["old-new", "offset", "endpoint"]:
        out.append(
            f"|{labels[m]}|{avg(m):+.2f}|{avg(m) - avg('ancient'):+.2f}|{count(m)}|{angles[m]['movement']:.3f}°|{angles[m]['modern_angle']:.3f}°|{wins(f, m) if m != f else '—'}|"
        )
    out += ["", "| Case | Forward | Offset | Endpoint |", "|---|---:|---:|---:|"]
    for c in cases:
        out.append(
            "|"
            + c
            + "|"
            + "|".join(
                f"{margin(c, m):+.2f}" for m in ["old-new", "offset", "endpoint"]
            )
            + "|"
        )
    out += [
        "",
        "Reproduction uses the same two scripts with --matched after the dependency path. Rerun turn_report.py last.",
    ]
out += [
    "",
    "## Separate label changes",
    "",
    "Mean change in each label versus unchanged, in thousandths. Counts show how many images raised modern or lowered ancient. These descriptive checks were added after scoring.",
    "",
    "| Method | Modern change | Ancient change | Modern rose | Ancient fell |",
    "|---|---:|---:|---:|---:|",
]
for m in list(labels)[1:]:
    changes = [
        [1000 * (row(c, m)[w] - row(c, "ancient")[w]) for c in cases]
        for w in ["modern", "ancient"]
    ]
    up, down = changes
    out.append(
        f"|{labels[m]}|{mean(up):+.2f}|{mean(down):+.2f}|{sum(x > 0 for x in up)}|{sum(x < 0 for x in down)}|"
    )
for seed in [11, 37]:
    for m in ["ancient", "modern"]:
        assert (
            Path(f"turns/lighthouse_{seed}_{m}.jpg").read_bytes()
            == Path(f"shots/{m}-{seed}-4.jpg").read_bytes()
        )
Path("TURN_RESULTS.md").write_text("\n".join(out) + "\n", encoding="utf8")
print("Panel passed:", passed)
media = {}
for key in data:
    p = Path(
        "matched" if key.endswith(("_offset", "_endpoint")) else "turns", key + ".jpg"
    )
    with Image.open(p) as im:
        assert im.size == (512, 512)
        im.verify()
    media[key] = "data:image/jpeg;base64," + base64.b64encode(p.read_bytes()).decode()
payload = dict(
    cases=cases, labels=labels, angles=angles, tests=tests, passed=passed, scores=data
)
Path("turn_data.js").write_text("const B=" + json.dumps(payload) + ";")
html = Path("turn.html").read_text(encoding="utf8")
html = html.replace(
    '<script src="turn_data.js"></script>',
    "<script>"
    + Path("turn_data.js").read_text()
    + "const media="
    + json.dumps(media)
    + "</script>",
)
html = html.replace(
    '<script src="turn_ui.js"></script>',
    "<script>" + Path("turn_ui.js").read_text(encoding="utf8") + "</script>",
)
Path("../BorrowedTurn.html").write_text(html, encoding="utf8")
