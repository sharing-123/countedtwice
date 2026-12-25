"""Write countedtwice.ipynb, run it against this checkout and save it with its output.

pip install nbformat nbclient ipykernel matplotlib scikit-learn
python tools/notebook.py
"""

import os
import sys
from pathlib import Path

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parent.parent
RAW = "https://raw.githubusercontent.com/sharing-123/countedtwice/main/"
SITE = "https://sharing-123.github.io/countedtwice/"
INSTALL = "%pip install -q git+https://github.com/sharing-123/countedtwice scikit-learn matplotlib"
cells = []


def md(text):
    cells.append(nbformat.v4.new_markdown_cell(text.strip()))


def code(text):
    cells.append(nbformat.v4.new_code_cell(text.strip()))


md(f"""
<p align="center"><img src="{RAW}assets/banner.webp" width="100%" alt="countedtwice, the same arrays deposited under two names"></p>

<p align="center"><a href="{SITE}">The 3D page</a> &nbsp;·&nbsp; <a href="https://github.com/sharing-123/countedtwice">The code</a> &nbsp;·&nbsp; <a href="https://github.com/sharing-123/countedtwice/tree/main/study">The study</a></p>
""")
md("""
## The live 3D page

Scroll inside the frame to walk past the seven scenes. Run the cell below if the frame is empty.
""")
code(f"""
from IPython.display import IFrame

IFrame("{SITE}", width="100%", height=700)
""")
md("""
# Is your validation cohort really a second cohort?

You trained a signature on one public dataset and it did well on another. Before you call that external validation, make sure the second dataset does not hold the same arrays as the first.

This notebook takes two well-known infarction datasets, finds the arrays they share, and shows what those arrays do to a model that has learned nothing. It needs no account and no files of your own. In Google Colab choose Runtime and then Run all, and it finishes in a minute or two.

## 1. Install
""")
code(INSTALL)
md("""
## 2. Load two datasets

GSE59867 and GSE62646 both hold blood samples of patients with a heart attack and of patients with stable coronary disease. To keep things quick we use a random 4,000 of the 19,036 genes they have in common, and only the samples taken on admission or from stable patients. The numbers below therefore differ a little from those in the study.
""")
code(f"""
import pandas as pd
import countedtwice

DATA = "{RAW}examples/"
pd.read_csv(DATA + "samples.csv").groupby(["series", "group"]).size().unstack()
""")
code("""
first = pd.read_csv(DATA + "first_series.csv.gz", index_col=0)
second = pd.read_csv(DATA + "second_series.csv.gz", index_col=0)
second.iloc[:4, :5]
""")
md("""
## 3. Ask whether any array appears twice

One call. It correlates every sample of one table with every sample of the other.
""")
code("""
pairs = countedtwice.compare(first, second)
print(len(pairs), "of", second.shape[1], "samples have a twin in the first dataset")
pairs.head(8)
""")
md("""
| Column | What it tells you |
|---|---|
| correlation | Spearman correlation between the two samples |
| score | How much closer this partner is than the next best one. Ordinary samples score about 1. |
| verdict | `same array` from a score of 6 with a correlation of at least 0.9, otherwise `look closer` |
| known_to_geo | Whether GEO itself links the two samples. It can only be true when you load the original GEO files. |

### See it

Each row is a sample of the second dataset, and each column is a sample of the first. The samples are sorted so that partners meet on the diagonal.
""")
code("""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

INK, PEARL, GOLD, BLUE, RUBY = "#081230", "#f3efe6", "#e3bd72", "#6f95ff", "#ff5c7a"
plt.rcParams.update({"figure.facecolor": INK, "axes.facecolor": INK, "text.color": PEARL, "axes.labelcolor": PEARL, "xtick.color": PEARL,
                     "ytick.color": PEARL, "axes.edgecolor": "#24356b", "font.size": 12, "axes.spines.top": False, "axes.spines.right": False})

r = np.corrcoef(second[pairs["second"]].rank().T, first[pairs["first"]].rank().T)[: len(pairs), len(pairs) :]
fig, ax = plt.subplots(figsize=(7.6, 6.2))
image = ax.imshow(r, cmap=LinearSegmentedColormap.from_list("night", [INK, "#1d48c8", PEARL, GOLD]), vmin=np.quantile(r, 0.02), vmax=1)
ax.set(xlabel="samples of GSE59867", ylabel="samples of GSE62646", xticks=[], yticks=[])
ax.set_title("39 patients, two records each", loc="left", fontsize=17, pad=12)
fig.colorbar(image, label="Spearman correlation", shrink=0.8)
plt.show()
""")
md("""
## 4. A model that looks validated

Train a classifier on the first dataset and test it on the second, as many papers do.
""")
code("""
from sklearn.metrics import roc_auc_score
from sklearn.svm import SVC

group = pd.read_csv(DATA + "samples.csv", index_col="sample")["group"] == "infarction"


def scale(table):
    return ((table.T - table.mean(axis=1)) / table.std(axis=1)).fillna(0)


X, Z = scale(first), scale(second)
y, truth = group[X.index].to_numpy(), group[Z.index].to_numpy()

model = SVC().fit(X, y)
print(f"AUC in the second dataset {roc_auc_score(truth, model.decision_function(Z)):.3f}")
""")
md("""
That looks like a success. The next step shows why it cannot count as one.

## 5. Now teach it nonsense

We shuffle the diagnoses of the training patients. Nothing is left to learn, so an honest test has to come out near 0.5. If the test samples are copies of the training samples, the model only has to recognise them.

In each round half of the shared patients keep their arrays in the training data and the other half are taken out. The same model is then scored on both halves.
""")
code("""
twin = pairs.set_index("second")["first"]
shared = np.array([s in twin.index for s in Z.index])
partner = np.array([X.index.get_loc(twin[s]) if s in twin.index else -1 for s in Z.index])


def one_round(rng, shuffle):
    seen = np.zeros(len(Z), bool)
    for label in (True, False):
        own = np.flatnonzero(shared & (truth == label))
        seen[rng.choice(own, len(own) // 2, replace=False)] = True
    unseen = shared & ~seen
    train = np.setdiff1d(np.arange(len(X)), partner[unseen])
    labels = y.copy()
    if shuffle:
        labels[train] = rng.permutation(labels[train])
        genes = rng.choice(X.shape[1], 2000, replace=False)
        # a copy is judged by the shuffled diagnosis that the model was taught for it
        target = np.where(seen, labels[partner], truth)
        target[unseen] = rng.permutation(truth[unseen])
    else:
        gap = np.abs(X.values[train][labels[train]].mean(0) - X.values[train][~labels[train]].mean(0))
        genes = rng.choice(np.argsort(-gap)[:300], 10, replace=False)
        target = truth
    score = SVC().fit(X.values[train][:, genes], labels[train]).decision_function(Z.values[:, genes])
    return [roc_auc_score(target[k], score[k]) if len(set(target[k])) == 2 else np.nan for k in (seen, unseen)]


rng = np.random.default_rng(2026)
noise = np.array([one_round(rng, shuffle=True) for _ in range(200)])
real = np.array([one_round(rng, shuffle=False) for _ in range(200)])

pd.DataFrame(
    {"array was in training": [np.nanmean(real[:, 0]), np.nanmean(noise[:, 0])], "array was not": [np.nanmean(real[:, 1]), np.nanmean(noise[:, 1])]},
    index=["real diagnoses", "shuffled diagnoses"],
).round(3)
""")
code("""
fig, axes = plt.subplots(1, 2, figsize=(12, 4.4), sharey=True)
for ax, result, title in zip(axes, (real, noise), ("Real diagnoses", "Shuffled diagnoses")):
    bins = np.linspace(0, 1, 41)
    ax.hist(result[:, 1], bins, color=BLUE, alpha=0.85, label="array was not in training")
    ax.hist(result[:, 0], bins, color=GOLD, alpha=0.85, label="array was in training")
    ax.axvline(0.5, color=RUBY, lw=1.5, ls=":")
    ax.set_title(title, loc="left", fontsize=17, pad=12)
    ax.set_xlabel("AUC in 200 random splits")
axes[0].legend(frameon=False, loc="upper left")
axes[0].set_ylabel("splits")
plt.tight_layout()
plt.show()
""")
md("""
With the real diagnoses the two halves lie close together, because a strong signal leaves little room for the AUC to rise. With shuffled diagnoses the copies still give a perfect score. A test that noise can pass tells you nothing about the signature.

## 6. Take the copies out

Drop the shared arrays from one of the two datasets, and drop the other samples of the same patients as well if there are any. Then see what is left to test on.
""")
code("""
copies = pairs.loc[pairs.verdict == "same array", "second"]
clean = second.drop(columns=copies)
print(f"{second.shape[1]} samples before, {clean.shape[1]} after")
print("still shared:", len(countedtwice.compare(first, clean)))
""")
md("""
Three samples cannot validate anything. For this pair the honest answer is to find another cohort.

## 7. Check two datasets straight from GEO

Give it accession numbers and it fetches the files itself. This pair is small, and GEO already links its three shared control samples, as the last column shows.
""")
code("""
a, b = countedtwice.read("GSE71226"), countedtwice.read("GSE97320")
countedtwice.compare(a, b)
""")
md("""
The same check runs from a terminal. The exit code is 1 when an array appears twice, 0 when none does and 2 when the check could not run, so it can stop a pipeline.
""")
code("""
!countedtwice GSE71226 GSE97320
""")
md("""
## 8. Use your own data

Any CSV or TSV will do, as long as the first column names the probe or gene, there is one column for each sample and both files come from the same platform.

```python
mine = countedtwice.read("my_cohort.csv")
theirs = countedtwice.read("GSE62646")
countedtwice.compare(mine, theirs)
```

When both sides still have raw files, compare those too. `countedtwice.same_file("a.CEL.gz", "b.CEL")` looks at the content after decompression.

## 9. What it cannot see

It finds an array that was deposited twice. It does not reliably find the same person measured again on another array, the same RNA on another platform, or the same patients in a sequencing study. An empty table is good news and no proof that two cohorts are independent, so read both articles as well.

The expression values come from [GSE59867](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE59867) and [GSE62646](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE62646) in the Gene Expression Omnibus. Reusing samples is ordinary and often sensible, and nothing here suggests that anybody did wrong.
""")

for i, cell in enumerate(cells):
    cell["id"] = f"cell-{i:02d}"
book = nbformat.v4.new_notebook(cells=cells)
book.metadata = {
    "kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
    "colab": {"name": "countedtwice.ipynb"},
}

if __name__ == "__main__":
    os.environ["PATH"] = str(Path(sys.executable).parent) + os.pathsep + os.environ["PATH"]
    local = (ROOT / "examples").as_posix() + "/"
    for cell in cells:  # run against this checkout, not against what is on GitHub
        cell.source = cell.source.replace(RAW + "examples/", local) if cell.cell_type == "code" else cell.source
    install = next(c for c in cells if c.source == INSTALL)
    install.source = "pass"
    NotebookClient(book, timeout=300, kernel_name="python3").execute()
    install.source, install.outputs = INSTALL, []
    for cell in cells:
        if cell.cell_type == "code":
            cell.source = cell.source.replace(local, RAW + "examples/")
            cell.metadata = {}
    text = nbformat.writes(book)
    for secret in (str(ROOT), ROOT.as_posix(), str(Path.home()), Path.home().as_posix(), str(Path.home()).replace("\\", "\\\\")):
        assert secret not in text, f"the notebook mentions {secret}"
    (ROOT / "countedtwice.ipynb").write_text(text + "\n", encoding="utf8", newline="\n")
    print(sum(len(c.get("outputs", [])) for c in cells), "outputs saved")
