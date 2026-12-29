# A borrowed turn in FLUX

**Pass** under the [pre-render plan](TURN_PLAN.md), commit f99b406. All nine cases included.

| Check | Observed | Required |
|---|---:|---:|
|Forward over unchanged|9|7|
|Forward over reverse|9|7|
|Forward over both unrelated means|2|2|
|Modern over unchanged|9|7|
|Object retained on forward|8|7|

## Measured effects

Each score is 1,000 times the SigLIP cosine with “a photograph of modern” minus that with “a photograph of ancient”. A higher score can reflect loss of ancient features. The three-way object check cannot certify the object is present.

| Condition | Mean | Change vs unchanged | Wins vs unchanged | Object wins |
|---|---:|---:|---:|---:|
|Unchanged|-10.21|+0.00|—|8|
|Old → new|+11.38|+21.58|9|8|
|New → old|-15.09|-4.89|3|9|
|Cold → warm|-7.69|+2.52|7|9|
|Dark → bright|-8.75|+1.46|6|9|
|Explicit modern|+30.02|+40.23|9|9|

| Case | Unchanged | Old → new | New → old | Cold → warm | Dark → bright | Explicit modern |
|---|---:|---:|---:|---:|---:|---:|
|lighthouse_11|-16.31|-6.61|-16.76|-11.81|-15.34|+5.94|
|bridge_11|-23.62|+20.44|-25.90|-18.37|-21.05|+34.06|
|house_11|+4.79|+34.29|+5.49|+5.76|-4.31|+54.28|
|lighthouse_37|-11.13|-8.39|-15.53|-13.47|-11.71|+6.58|
|bridge_37|-15.74|+12.92|-31.08|-18.90|-19.96|+27.06|
|house_37|-11.07|+14.25|-3.45|-8.37|-2.65|+57.89|
|lighthouse_83|-17.83|-10.07|-16.25|-15.25|-15.57|+2.75|
|bridge_83|+3.37|+12.57|-22.09|+6.83|+8.27|+27.54|
|house_83|-4.32|+33.01|-10.28|+4.40|+3.60|+54.12|

## What moved

Subtract the block-8 state of “thing”, then turn the ancient vector in the plane defined by the donor pair. Leave everything outside that plane intact. Restore the origin. Modern is only used as a comparator. The vocabulary experiment used a different representation.

Before intervention, the ancient-to-modern angle is 45.628°.

| Donor | Donor turn | Movement of ancient | Remaining angle to modern |
|---|---:|---:|---:|
|Old → new|45.470°|33.914°|49.429°|
|New → old|45.470°|33.914°|64.492°|
|Cold → warm|42.811°|26.196°|53.644°|
|Dark → bright|44.840°|26.967°|51.196°|

Small exploratory panel with repeated subjects and seeds. The unrelated rotations differ in displacement. Scores are descriptive, with no attempt to infer generality from nine correlated cases.

To reproduce, use the [same environment](README.md) and run turn.py and turn_score.py with the path to PaintBySlidingConcepts2 as their first argument, followed by python turn_report.py. Rendering skips existing files.

## Exploratory follow-up

Added after viewing the first bridge. These controls reuse the same images as comparators. They share the original turn’s radius and angular displacement. See [the design](FOLLOWUP.md). The last column counts strict forward wins against each alternative.

|Method|Mean score|Change vs unchanged|Object wins|Movement|Angle to modern|Forward wins|
|---|---:|---:|---:|---:|---:|---:|
|Old → new|+11.38|+21.58|8|33.914°|49.429°|—|
|New minus old|+16.92|+27.13|8|33.914°|47.625°|1|
|Toward new|+20.20|+30.41|9|33.914°|39.803°|1|

| Case | Forward | Offset | Endpoint |
|---|---:|---:|---:|
|lighthouse_11|-6.61|-5.70|-7.23|
|bridge_11|+20.44|+25.62|+30.26|
|house_11|+34.29|+44.80|+50.90|
|lighthouse_37|-8.39|-7.52|-2.06|
|bridge_37|+12.92|+12.90|+16.68|
|house_37|+14.25|+30.01|+40.80|
|lighthouse_83|-10.07|-7.56|-7.16|
|bridge_83|+12.57|+18.83|+17.42|
|house_83|+33.01|+40.92|+42.19|

Reproduction uses the same two scripts with --matched after the dependency path. Rerun turn_report.py last.

## Separate label changes

Mean change in each label versus unchanged, in thousandths. Counts show how many images raised modern or lowered ancient. These descriptive checks were added after scoring.

| Method | Modern change | Ancient change | Modern rose | Ancient fell |
|---|---:|---:|---:|---:|
|Old → new|+7.80|-13.79|7|8|
|New → old|-1.36|+3.53|4|3|
|Cold → warm|-0.98|-3.50|3|8|
|Dark → bright|-1.69|-3.15|4|6|
|Explicit modern|+15.06|-25.17|9|9|
|New minus old|+10.74|-16.39|8|8|
|Toward new|+9.63|-20.78|7|9|
