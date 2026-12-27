<p align="center"><a href="https://sharing-123.github.io/countedtwice/"><img src="assets/banner.webp" width="100%" alt="countedtwice, a beating heart of 12,223 beads with the copies in gold"></a></p>

<h1 align="center">countedtwice</h1>

<p align="center"><em>Your signature passed in a second cohort. This checks whether you had already met the patients.</em></p>

<p align="center">
  <a href="https://colab.research.google.com/github/sharing-123/countedtwice/blob/main/countedtwice.ipynb"><img src="https://img.shields.io/badge/Open_in-Colab-e3bd72?style=for-the-badge&labelColor=081230&logo=googlecolab&logoColor=e3bd72" alt="Open the notebook in Colab"></a>
  <a href="https://sharing-123.github.io/countedtwice/"><img src="https://img.shields.io/badge/Live-3D_page-e3bd72?style=for-the-badge&labelColor=081230&logo=threedotjs&logoColor=e3bd72" alt="Open the 3D page"></a>
  <a href="https://pypi.org/project/countedtwice/"><img src="https://img.shields.io/badge/PyPI-0.1.0-e3bd72?style=for-the-badge&labelColor=081230&logo=pypi&logoColor=e3bd72" alt="countedtwice 0.1.0 on PyPI"></a>
  <a href="https://doi.org/10.5281/zenodo.25681434"><img src="https://img.shields.io/badge/DOI-10.5281%2Fzenodo.25681434-2348b8?style=for-the-badge&labelColor=081230" alt="DOI 10.5281/zenodo.25681434"></a>
  <a href="results/datasets.csv"><img src="https://img.shields.io/badge/Datasets_screened-203-e3bd72?style=for-the-badge&labelColor=081230" alt="203 datasets screened"></a>
  <a href="results/shared_pairs.csv"><img src="https://img.shields.io/badge/Arrays_counted_twice-786-b3123a?style=for-the-badge&labelColor=081230" alt="786 arrays counted twice"></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/Python-3.11_to_3.14-2348b8?style=for-the-badge&labelColor=081230&logo=python&logoColor=e3bd72" alt="Python 3.11 to 3.14"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-2348b8?style=for-the-badge&labelColor=081230" alt="MIT licence"></a>
</p>

<p align="center">Lies Dina Liastuti <a href="https://orcid.org/0000-0002-0489-3665"><img src="https://img.shields.io/badge/ORCID-0000--0002--0489--3665-2348b8?labelColor=081230" alt="ORCID 0000-0002-0489-3665"></a><br>
Muhammad Allam Rafi <a href="https://orcid.org/0009-0000-3771-4486"><img src="https://img.shields.io/badge/ORCID-0009--0000--3771--4486-2348b8?labelColor=081230" alt="ORCID 0009-0000-3771-4486"></a><br>
Averina Geffanie Suwana <a href="https://orcid.org/0000-0002-8514-7196"><img src="https://img.shields.io/badge/ORCID-0000--0002--8514--7196-2348b8?labelColor=081230" alt="ORCID 0000-0002-8514-7196"></a></p>

<p align="center"><a href="#try-it">How to use it</a> &nbsp;·&nbsp; <a href="https://colab.research.google.com/github/sharing-123/countedtwice/blob/main/countedtwice.ipynb">Notebook</a> &nbsp;·&nbsp; <a href="#what-we-found-in-203-datasets">Findings</a> &nbsp;·&nbsp; <a href="#why-a-small-gain-is-a-large-problem">Why it matters</a> &nbsp;·&nbsp; <a href="#how-a-pair-is-judged">Method</a> &nbsp;·&nbsp; <a href="#what-it-cannot-see">Limits</a> &nbsp;·&nbsp; <a href="study">The study</a></p>

<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/stats-light.svg">
  <img src="assets/stats-dark.svg" width="100%" alt="12,223 samples in 203 datasets, 1,812 pairs of datasets compared, 786 arrays counted twice, AUC of 1.00 for pure noise on copies">
</picture>

<p align="center"><a href="https://sharing-123.github.io/countedtwice/"><img src="assets/journey.webp" width="100%" alt="A walk through a midnight blue hall with seven scenes made of gold, glass and beads"></a></p>
<p align="center"><sub>One walk past all seven scenes. Every bead, thread and column is drawn from <a href="docs/evidence.json">evidence.json</a>. <a href="https://sharing-123.github.io/countedtwice/">Walk it yourself</a>.</sub></p>

Researchers often build a gene signature in one public dataset and confirm it in another. That only means something if the second dataset holds different samples. Sometimes it does not, and nobody says so on the page where you would look. countedtwice compares two expression datasets and lists every array that appears in both.

## Try it

The [notebook](https://colab.research.google.com/github/sharing-123/countedtwice/blob/main/countedtwice.ipynb) runs in your browser and shows every step with its output.

### 1. Install

```bash
pip install countedtwice
```

### 2. Compare two datasets

Give it GEO accession numbers, GEO series matrix files, or your own CSV and TSV tables with one row for each probe and one column for each sample.

```bash
countedtwice GSE59867 GSE62646
```

To try it without a download, clone this repository and use the extract in [examples](examples).

```bash
countedtwice examples/first_series.csv.gz examples/second_series.csv.gz
```

```text
first     157 samples
second     42 samples

39 of 42 samples in the smaller table are in the other one too.
Neither table carries a GEO link between them.

     first     second  correlation  score    verdict  known_to_geo
GSM1448364 GSM1530791       0.9991   12.1 same array         False
GSM1448485 GSM1530848       0.9991   11.4 same array         False
GSM1448433 GSM1530824       0.9992   11.2 same array         False
...
```

The exit code is 1 when an array appears twice, 0 when none does and 2 when the check could not run. Add `--out pairs.csv` to save every pair or `--json` for a machine.

### 3. Or do it in Python

```python
import countedtwice

first = countedtwice.read("GSE59867")
second = countedtwice.read("GSE62646")
pairs = countedtwice.compare(first, second)

copies = pairs.loc[pairs.verdict == "same array", "second"]
clean = second.drop(columns=copies)  # what is left to validate on
```

### 4. Confirm with the raw files

```python
countedtwice.same_file("GSM1448364.CEL.gz", "GSM1530791.CEL.gz")  # compares the content, not the names
```

| Verdict | What it means | What to do |
|---|---|---|
| same array | The partner is at least six times closer than the next best sample, with a correlation of 0.9 or more. | Compare the raw files, then drop one copy. |
| look closer | The partner stands out, but less clearly. It can be a coincidence. | Read both sample records. |
| known to GEO | GEO links the two samples itself, or both series list the same sample. | Nothing is hidden. It still cannot validate. |

## What we found in 203 datasets

We screened the cardiovascular expression arrays in the Gene Expression Omnibus, which came to 12,223 samples and 1,812 pairs of datasets on the same platform. Six pairs shared arrays. GEO links the copies itself in three of them. In the other three we found no note on the series pages or in the sample records.

<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/pairs-light.svg">
  <img src="assets/pairs-dark.svg" width="100%" alt="Share of the smaller dataset that is also in its partner, for six pairs">
</picture>

<table>
<tr>
<td width="50%"><img src="assets/atlas.webp" width="100%" alt="A globe of 203 beads joined by fine blue lines, with six thick cords"><br><sub>203 datasets, a hair of light for each comparison and a cord for each pair that shares arrays. Ruby cords have no note in GEO.</sub></td>
<td width="50%"><img src="assets/chips.webp" width="100%" alt="Two boards of 576 columns that slide over one another"><br><sub>576 genes of one array under its two names. The columns match when one board is laid over the other.</sub></td>
</tr>
</table>

Such pairs are rare. Of the 1,716 pairs that involved a dataset we had not seen before, one was confirmed by its raw files and undisclosed, which is 0.06% (95% CI 0.00 to 0.32). They matter because of which datasets they are. Europe PMC finds 59 articles that name both infarction datasets and 60 that name both pulmonary hypertension datasets.

<p align="center"><img src="assets/twins.webp" width="100%" alt="95 gold threads between two rings of beads"></p>
<p align="center"><sub>The 98 samples of GSE62646 at the bottom and the 95 threads that lead from them into GSE59867. Three samples are new.</sub></p>

## Why a small gain is a large problem

We trained on one infarction dataset and tested on the other 500 times. Each time half of the shared patients kept their arrays in the training data and the other half lost theirs, so the two halves differed in nothing else. Seeing the arrays raised the AUC of a support vector machine by 0.073 (95% CI 0.042 to 0.109) and that of a logistic regression by 0.031 (0.013 to 0.056).

That sounds harmless. Then we shuffled the diagnoses. The model had nothing to learn, yet it repeated the made-up diagnosis of every array it had seen and scored 1.00 against those labels. On the other arrays it scored 0.49. A test that noise can pass cannot tell you whether your signature is real.

<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/effect-light.svg">
  <img src="assets/effect-dark.svg" width="100%" alt="With real diagnoses the two halves lie close together, with shuffled diagnoses the seen half scores 1.0 and the unseen half 0.5">
</picture>

<table>
<tr>
<td width="50%"><img src="assets/split.webp" width="100%" alt="Gold and blue beads falling into two histograms that overlap"><br><sub>Real diagnoses. Each bead is one of 500 splits, gold for arrays the model had seen.</sub></td>
<td width="50%"><img src="assets/noise.webp" width="100%" alt="A tower of gold beads at 1.0 beside a low blue hill around 0.5"><br><sub>Shuffled diagnoses. All 500 gold beads land on 1.0.</sub></td>
</tr>
</table>

It does not take many copies. With shuffled diagnoses, a test set in which one sample in four was a copy already reached an AUC of 0.69.

<p align="center"><img src="assets/dose.webp" width="100%" alt="Five glass vessels filled to 0.50, 0.69, 0.84, 0.94 and 1.00"></p>
<p align="center"><sub>The AUC of a worthless logistic regression as the share of copies rises from none to all. The red line is a coin toss.</sub></p>

The gain with real diagnoses depends on the task. It was 0.195 in dilated cardiomyopathy, with only eight controls, and close to zero in pulmonary hypertension, where the AUC was near 1.00 to begin with. Those comparisons were exploratory. All numbers are in [results](results).

## How a pair is judged

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#0d1d4d", "primaryTextColor": "#f3efe6", "primaryBorderColor": "#e3bd72", "lineColor": "#b9924c", "fontFamily": "Georgia"}}}%%
flowchart LR
    A[Two datasets on<br>one platform] --> B[Correlate every sample<br>with every other]
    B --> C{Each other's<br>best match?}
    C -- no --> D[Ordinary samples]
    C -- yes --> E{How much closer than<br>the second best?}
    E -- under 2 times --> D
    E -- 2 to 6 times --> F[Look closer]
    E -- over 6 times --> G{Correlation<br>0.9 or more?}
    G -- no --> F
    G -- yes --> H[Same array]
```

A high correlation alone says little, because two blood samples from strangers correlate well too. The score therefore asks how much closer the best partner is than the runner-up. It is one minus the second-best Spearman correlation, divided by one minus the best. The study used the score by itself. The tool also asks for a correlation of 0.9, since the study had one probable false alarm with a high score and a correlation of only 0.77.

[doppelgangR](https://doi.org/10.1093/jnci/djw146) was there first and looks for a wider range of duplicates. In our Python version of its method it found all shared arrays in two of the six pairs, some in two and none in two. It fits one distribution to all correlations, so a dataset full of copies can hide them. We could not run the original R package, and its results may differ.

## What it cannot see

It finds an array that was deposited twice. It does not reliably find the same person measured again on a second array, the same RNA on another platform, or the same patients in a sequencing study. An empty result is good news and no proof that two cohorts are independent.

We defined the six pairs with this very score, so we cannot tell you how many shared arrays it misses. The main effect was measured in a single pair with 39 shared test samples. The protocol was hashed and time-stamped before the external data were downloaded but was not registered at that time, and [every later change](study/protocol.md#changes) is listed.

Reusing samples is ordinary and often the sensible thing to do. The later Kawasaki article says openly that earlier patients were included. Nothing here suggests that anybody did wrong, only that a reader of GEO could miss it.

## Rebuild this page

<table>
<tr>
<td width="68%"><img src="assets/heart.webp" width="100%" alt="A beating heart made of 12,223 beads, 786 of them gold"><br><sub>One bead for each of 12,223 samples. The 786 gold ones are the second copy of an array.</sub></td>
<td width="32%"><img src="assets/phone.webp" width="100%" alt="The same walk on a phone"><br><sub>The page in <a href="docs">docs</a> fits a phone too.</sub></td>
</tr>
</table>

| Command | What it rebuilds |
|---|---|
| `python showcase/evidence.py` | [docs/evidence.json](docs/evidence.json) from the tables in [results](results) |
| `python showcase/figures.py` | the figures on this page |
| `python showcase/record.py` | the moving pictures |
| `python tools/notebook.py` | the notebook, with its output |

Found another pair? [CONTRIBUTING.md](CONTRIBUTING.md) says how to report it. To cite the work, use the button on the right or [CITATION.cff](CITATION.cff). The expression values come from the [Gene Expression Omnibus](https://www.ncbi.nlm.nih.gov/geo/) and belong to the groups that deposited them. The code is under the [MIT licence](LICENSE).
