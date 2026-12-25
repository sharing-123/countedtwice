# Protocol

This is an English summary. The frozen text is in [original/PROTOKOL.md](original/PROTOKOL.md). It was hashed and time-stamped on 25 December 2026. It was not registered before the data were opened, so the study is not preregistered.

## Questions

1. Is the AUC of a signature higher for test samples whose arrays were in the training data than for test samples whose arrays were not? The effect counts as shown when the lower limit of the 95% confidence interval is above zero.
2. In what proportion of same-platform dataset pairs does at least one array appear in both? This is descriptive and has no success criterion.
3. What proportion of articles that use both infarction datasets does not mention possible overlap? The criterion is a lower limit above 50%.

## Data

Human expression-array series in GEO with a cardiovascular term in the title, 6 to 2,000 samples, one platform, and at least one other eligible series on that platform. SuperSeries are left out. Reuse that GEO already discloses is reported separately.

## Detection

Spearman correlation between all samples of two datasets. The score is one minus the second-best correlation, divided by one minus the best, and two samples have to be each other's best match. A score of 2 or more is flagged. Identical MD5 checksums of the decompressed CEL files confirm a pair. Without raw files, a score of 6 or more counts as probable.

## Primary comparison

Train on GSE59867 and test on GSE62646. In each of 500 repetitions, half of the shared patients keep their arrays in the training data and the other half lose theirs. The same model is scored on both halves. The design is repeated with shuffled labels and with 0, 25, 50, 75 and 100% of the arrays shared.

## Changes

| | Change | When |
|---|---|---|
| A1 | Patient-level bootstrap chosen for the confidence interval | after seeing the spread across repetitions |
| A2 | Analysis by number of genes, exploratory | after the primary result |
| A3 | Note that the training set shrinks as sharing falls | after the primary result |
| A4 | Article reading extended to the pulmonary hypertension pair | before it was run |
| A5 | doppelgangR method rewritten in Python, default cut-off | before it was run |
| A6 | Full checksums planned for two more pairs | before it was run |
| A7 | Primary design repeated in three other pairs, exploratory | before it was run |
| A8 | Mismatch between raw files and matrices reported as found | before it was run |
| A9 | Original articles read for statements on reuse | before it was run |
| A10 | First 192 KB of each CEL file compared, because downloads were too slow | before it was run |
| A11 | Reuse notes looked up in the GEO sample records as well as on the series pages. Two pairs that had been counted as undisclosed turned out to be linked in GEO | correction at the final check |

A11 changed the count of confirmed and undisclosed external pairs from 2 to 1 of 1,716, and the count that includes probable pairs from 4 to 3.
