"""Re-score the overnight controls directly from per-question records."""

import json
from pathlib import Path
from statistics import mean
from op_data import both, test


def extra():
    audit = json.loads(Path("op_audit.json").read_text())
    q = both(test)
    out = {}
    for k, r in audit.items():
        p = r["per_query"]
        hits = sum(p[x]["rank"] == 1 for x, y in q)
        assert hits == r["first"]
        out[k] = dict(
            hits=hits,
            raw=sum(p[x]["raw"] == " " + y for x, y in q),
            top5=sum(p[x]["rank"] <= 5 for x, y in q),
            mrr=mean(1 / p[x]["rank"] for x, y in q),
            predictions={x: p[x]["top"][0] for x, y in q},
        )
    s = Path("sense_results.json")
    senses = json.loads(s.read_text()) if s.exists() else []
    controls = Path("sense_controls.json")
    if controls.exists():
        for name, rows in json.loads(controls.read_text()).items():
            assert len(senses) == len(rows) == 20
            for r, v in zip(senses, rows):
                r[name] = v
    return out, senses


if __name__ == "__main__":
    a, s = extra()
    q = both(test)
    A = {x for x, y in q if a["live"]["predictions"][x] == y}
    B = {x for x, y in q if a["shift7"]["predictions"][x] == y}
    print(len(A & B), sorted(A - B), sorted(B - A))
    report = [
        "# What did the signal transfer?",
        "",
        "The question was whether one fixed intervention could get a frozen Qwen model to supply the other side of a contrast, with no supplied answer and no demonstrations at test time. Proximity of antonyms was a baseline.",
        "",
        "**The shared intervention beats the tested arithmetic baselines. Its specificity to opposites is unresolved.** It gets 110/138 exact answers, including 44/69 pairs in both directions. The strongest arithmetic baseline gets 74/138 and the unmodified arrow query gets 65. The live eight-example prompt gets 123.",
        "",
        "## What was injected",
        "",
        "Take the mean difference between Qwen3-4B activations with and without eight demonstrations, measured on eight unrelated probe nouns. Add the same two residual vectors to the word and arrow after block 19 at gain 1.5. Development pairs chose the depth and gain. This is related to [function vectors](https://arxiv.org/abs/2310.15213), with a residual difference here in place of isolating specific heads. The model could already know the tested words and relationships.",
        "",
        "## Why the first pass needs a qualification",
        "",
        "The original pass used shift 1 as its mismatched control. Claude subsequently tested all seven shifts. Shift 7 ties at 110 and gets 106 raw exact answers versus 110. Both methods succeed on 107 of the same questions. The counts across shifts vary widely and the comparisons share one word list. They are not seven independent datasets.",
        "",
        "The shifted prompts keep the same donor words, task syntax and answer vocabulary. Their pairings change. Unrelated nouns also help, but copying does not. These results cannot allocate a precise fraction of the benefit to format alone. They leave open a task cue, output vocabulary, particular word order, and the model’s pre-existing knowledge.",
        "",
        "| Prefix or intervention | First | Raw first | Top five | MRR |",
        "|---|---:|---:|---:|---:|",
    ]
    for k, r in a.items():
        report.append(f"|{k}|{r['hits']}|{r['raw']}|{r['top5']}|{r['mrr']:.4f}|")
    report += [
        "",
        "Filtered first removes the query and restricts candidates to 23,789 leading-space tokens. Raw first uses the entire vocabulary, allowing repetitions. The difference matters especially for copying.",
        "",
        "## The six disagreements in correctness",
        "",
        "| Source | Key | True prefix | Shift 7 |",
        "|---|---|---|---|",
    ]
    for x, y in q:
        if x in A ^ B:
            report.append(
                f"|{x}|{y}|{a['live']['predictions'][x]}|{a['shift7']['predictions'][x]}|"
            )
    if s:
        report += [
            "",
            "## Exploratory meaning cues",
            "",
            "These 20 hand-picked questions include known errors and training words. They are excluded from the held-out score. Each query has a topic on a line above the word and arrow.",
            "",
            "| Input | Topic | Key | Without signal | With signal |",
            "|---|---|---|---|---|",
        ]
        for r in s:
            report.append(
                "|"
                + "|".join(
                    [
                        r["x"],
                        r["topic"],
                        r["target"],
                        r["base"]["top"][0],
                        r["signal"]["top"][0],
                    ]
                )
                + "|"
            )
        for k in ["base", "signal"]:
            report.append(
                "\n"
                + k
                + " correct = "
                + str(sum(r[k]["top"][0] == r["target"] for r in s))
                + "/20"
            )
    if s and "shift7" in s[0]:
        report += [
            "",
            "### Shuffled meaning check",
            "",
            "This additional comparison was designed after observing the result for light. Each signal uses the same gain. Raw uses the full vocabulary. Both counts a word only if both cues produced the specified first answer.",
            "",
            "| Signal | First / 20 | Raw / 20 | Both / 10 | Light, weight | Light, brightness |",
            "|---|---:|---:|---:|---|---|",
        ]
        for k in ["base", "signal"] + [f"shift{i}" for i in range(1, 8)]:
            hit = [r[k]["top"][0] == r["target"] for r in s]
            raw = sum(r[k]["raw"] == " " + r["target"] for r in s)
            complete = sum(x and y for x, y in zip(hit[::2], hit[1::2]))
            report.append(
                f"|{k}|{sum(hit)}|{raw}|{complete}|{s[0][k]['top'][0]}|{s[1][k]['top'][0]}|"
            )
    report += [
        "",
        "## Decision",
        "",
        "Keep this as a reproducible task-steering demonstration. A stronger claim would require a task switch on the same inputs with the same output set and counterbalanced demonstration orders. The output should follow the demonstrated relation rather than a familiar association. Further lighthouse images cannot resolve that distinction.",
        "",
        "The six FLUX scenes render predicted words literally. They do not measure transfer of the hidden signal to the image generator. [All predictions and method scores](OPPOSITE_RESULTS.md) · [Overnight audit](OP_AUDIT_RESULTS.md) · [Original plan](OPPOSITE_PLAN.md)",
    ]
    Path("OP_SUMMARY.md").write_text("\n".join(report) + "\n", encoding="utf8")
