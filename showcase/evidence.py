"""Collect the numbers behind the page in docs/ and the figures in the README. Reads only this repository."""

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import countedtwice  # noqa: E402

R = ROOT / "results"
screen = json.loads((R / "screen.json").read_text())
shared = pd.read_csv(R / "shared_pairs.csv")
datasets = pd.read_csv(R / "datasets.csv")
effect = pd.read_csv(R / "effect_of_sharing.csv")
splits = pd.read_csv(R / "splits_infarction.csv")
doses = pd.read_csv(R / "partial_sharing.csv")
place = {s: i for i, s in enumerate(datasets.series)}

first, second = (countedtwice.read(ROOT / f"examples/{n}_series.csv.gz") for n in ("first", "second"))
twin = countedtwice.compare(first, second).iloc[0]
genes = first.index[:: len(first) // 576][:576]
chip = [t.loc[genes].rank(pct=True).round(3).tolist() for t in (first[twin["first"]], second[twin["second"]])]

evidence = {
    "screen": screen,
    "copies": int(shared.shared.sum()),
    "undisclosed": int((shared.disclosed_in_geo == "no").sum()),
    "datasets": datasets.samples.tolist(),
    "platforms": datasets.platform.astype("category").cat.codes.tolist(),
    "pairs": [
        {
            "a": place[p.pair.split("/")[0]],
            "b": place[p.pair.split("/")[1]],
            "name": p.condition,
            "pair": p.pair,
            "shared": p.shared,
            "of": p.smaller_dataset,
            "disclosed": p.disclosed_in_geo != "no",
            "doppelgangr": p.flagged_by_doppelgangr_method,
        }
        for p in shared.itertuples()
    ],
    "chip": {"first": twin["first"], "second": twin["second"], "correlation": twin.correlation, "values": chip},
    "effect": effect.to_dict("records"),
    "splits": {c: splits[c].round(3).tolist() for c in splits if "svm" in c},
    "doses": doses.to_dict("records"),
}
(ROOT / "docs/evidence.json").write_text(
    json.dumps(evidence, separators=(",", ":"), allow_nan=False) + "\n", encoding="utf8", newline="\n"
)
print(evidence["copies"], evidence["undisclosed"], twin.to_dict(), (ROOT / "docs/evidence.json").stat().st_size)
