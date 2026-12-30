# What did the signal transfer?

The question was whether one fixed intervention could get a frozen Qwen model to supply the other side of a contrast, with no supplied answer and no demonstrations at test time. Proximity of antonyms was a baseline.

**The shared intervention beats the tested arithmetic baselines. Its specificity to opposites is unresolved.** It gets 110/138 exact answers, including 44/69 pairs in both directions. The strongest arithmetic baseline gets 74/138 and the unmodified arrow query gets 65. The live eight-example prompt gets 123.

## What was injected

Take the mean difference between Qwen3-4B activations with and without eight demonstrations, measured on eight unrelated probe nouns. Add the same two residual vectors to the word and arrow after block 19 at gain 1.5. Development pairs chose the depth and gain. This is related to [function vectors](https://arxiv.org/abs/2310.15213), with a residual difference here in place of isolating specific heads. The model could already know the tested words and relationships.

## Why the first pass needs a qualification

The original pass used shift 1 as its mismatched control. Claude subsequently tested all seven shifts. Shift 7 ties at 110 and gets 106 raw exact answers versus 110. Both methods succeed on 107 of the same questions. The counts across shifts vary widely and the comparisons share one word list. They are not seven independent datasets.

The shifted prompts keep the same donor words, task syntax and answer vocabulary. Their pairings change. Unrelated nouns also help, but copying does not. These results cannot allocate a precise fraction of the benefit to format alone. They leave open a task cue, output vocabulary, particular word order, and the model’s pre-existing knowledge.

| Prefix or intervention | First | Raw first | Top five | MRR |
|---|---:|---:|---:|---:|
|live|110|110|133|0.8664|
|shift1|101|89|122|0.8049|
|shift2|80|64|102|0.6596|
|shift3|78|69|110|0.6670|
|shift4|56|42|92|0.5267|
|shift5|78|61|110|0.6643|
|shift6|78|52|103|0.6501|
|shift7|110|106|128|0.8609|
|mismatch_mean|84|68|117|0.7084|
|copy|37|0|72|0.3891|
|unrelated|84|63|114|0.7020|
|true_minus_mismatch|94|78|121|0.7626|
|tmm_rescaled|103|94|127|0.8279|

Filtered first removes the query and restricts candidates to 23,789 leading-space tokens. Raw first uses the entire vocabulary, allowing repetitions. The difference matters especially for copying.

## The six disagreements in correctness

| Source | Key | True prefix | Shift 7 |
|---|---|---|---|
|smooth|rough|jag|rough|
|blunt|sharp|soft|sharp|
|liquid|solid|gas|solid|
|safe|dangerous|dangerous|unsafe|
|back|front|front|forward|
|remember|forget|forget|this|

## Exploratory meaning cues

These 20 hand-picked questions include known errors and training words. They are excluded from the held-out score. Each query has a topic on a line above the word and arrow.

| Input | Topic | Key | Without signal | With signal |
|---|---|---|---|---|
|light|weight|heavy|medium|heavy|
|light|brightness|dark|brightness|dark|
|hard|texture|soft|soft|soft|
|hard|difficulty|easy|medium|impossible|
|right|direction|left|left|left|
|right|correctness|wrong|correct|wrong|
|short|height|tall|height|tall|
|short|length|long|long|long|
|hot|temperature|cold|cold|cold|
|hot|spice|mild|cold|cold|
|present|attendance|absent|absent|absent|
|present|time|past|past|past|
|free|cost|paid|cost|paid|
|free|captivity|captive|captive|captive|
|open|door|closed|door|closed|
|open|secret|hidden|close|close|
|high|altitude|low|low|low|
|high|sobriety|sober|low|low|
|old|age|young|new|new|
|old|novelty|new|new|new|

base correct = 9/20

signal correct = 15/20

### Shuffled meaning check

This additional comparison was designed after observing the result for light. Each signal uses the same gain. Raw uses the full vocabulary. Both counts a word only if both cues produced the specified first answer.

| Signal | First / 20 | Raw / 20 | Both / 10 | Light, weight | Light, brightness |
|---|---:|---:|---:|---|---|
|base|9|5|1|medium|brightness|
|signal|15|15|5|heavy|dark|
|shift1|10|10|2|dark|dark|
|shift2|10|10|2|weight|dark|
|shift3|7|6|1|medium|brightness|
|shift4|6|4|2|medium|brightness|
|shift5|8|8|1|medium|brightness|
|shift6|9|8|2|weight|brightness|
|shift7|13|13|4|medium|dark|

## Decision

Keep this as a reproducible task-steering demonstration. A stronger claim would require a task switch on the same inputs with the same output set and counterbalanced demonstration orders. The output should follow the demonstrated relation rather than a familiar association. Further lighthouse images cannot resolve that distinction.

The six FLUX scenes render predicted words literally. They do not measure transfer of the hidden signal to the image generator. [All predictions and method scores](OPPOSITE_RESULTS.md) · [Overnight audit](OP_AUDIT_RESULTS.md) · [Original plan](OPPOSITE_PLAN.md)
