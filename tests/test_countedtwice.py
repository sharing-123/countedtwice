import csv
import gzip
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import countedtwice
from countedtwice.cli import main

ROOT = Path(__file__).resolve().parent.parent
FIRST, SECOND = ROOT / "examples/first_series.csv.gz", ROOT / "examples/second_series.csv.gz"


@pytest.fixture(scope="module")
def tables():
    return countedtwice.read(FIRST), countedtwice.read(SECOND)


def random_table(seed, samples, prefix, rows=1500):
    rng = np.random.default_rng(seed)
    level = np.random.default_rng(0).normal(8, 2, (rows, 1))
    return pd.DataFrame(
        level + rng.normal(0, 1, (rows, samples)), [f"g{i}" for i in range(rows)], [f"{prefix}{i}" for i in range(samples)]
    )


def test_finds_the_39_shared_arrays_of_the_infarction_pair(tables):
    pairs = countedtwice.compare(*tables)
    same = pairs[pairs.verdict == "same array"]
    truth = pd.read_csv(ROOT / "results/flagged_sample_pairs.csv")
    truth = set(zip(truth.sample_a, truth.sample_b, strict=True))
    assert len(same) == 39
    assert set(zip(same["first"], same["second"], strict=True)) <= truth


def test_unrelated_samples_are_left_alone():
    assert countedtwice.compare(random_table(1, 20, "a"), random_table(2, 15, "b")).empty


def test_finds_a_copy_after_rescaling():
    a, b = random_table(1, 20, "a"), random_table(2, 15, "b")
    b["copy"] = 2 ** a["a7"]
    found = countedtwice.compare(a, b)
    assert found.loc[0, ["first", "second", "verdict"]].tolist() == ["a7", "copy", "same array"]
    assert not found.known_to_geo.any()


def test_a_high_score_with_a_low_correlation_is_not_called_the_same():
    rng = np.random.default_rng(3)
    a = pd.DataFrame(rng.normal(size=(1500, 5)), columns=list("abcde"))
    b = pd.DataFrame(rng.normal(size=(1500, 5)), columns=list("vwxyz"))
    b["v"] = a["a"] + rng.normal(0, 0.55, 1500)
    a.index = b.index = a.index.astype(str)
    assert countedtwice.compare(a, b).verdict.tolist() == ["look closer"]


def test_refuses_tables_that_cannot_be_compared():
    a = random_table(1, 5, "a")
    with pytest.raises(countedtwice.CountedTwiceError, match="same platform"):
        countedtwice.compare(a, a.rename(index=lambda i: "x" + i))
    with pytest.raises(countedtwice.CountedTwiceError, match="three samples"):
        countedtwice.compare(a, a.iloc[:, :2])


def series_matrix(path, table, relation):
    with gzip.open(path, "wt", encoding="utf8", newline="") as f:
        f.write('!Series_title\t"made up"\n')
        w = csv.writer(f, delimiter="\t", quoting=csv.QUOTE_ALL, lineterminator="\n")
        f.write("!Sample_geo_accession\t")
        w.writerow(table.columns)
        f.write("!Sample_relation\t")
        w.writerow([relation.get(c, "") for c in table.columns])
        f.write("!series_matrix_table_begin\n")
        table.to_csv(f, sep="\t", index_label="ID_REF")
        f.write("!series_matrix_table_end\n")


def test_reads_geo_files_and_the_links_in_them(tmp_path):
    a = random_table(1, 6, "GSM10")
    b = random_table(2, 5, "GSM20")
    b["GSM209"] = a["GSM103"]
    series_matrix(tmp_path / "a.txt.gz", a, {})
    series_matrix(tmp_path / "b.txt.gz", b, {"GSM209": "Reanalysis of: GSM103"})
    found = countedtwice.compare(countedtwice.read(tmp_path / "a.txt.gz"), countedtwice.read(tmp_path / "b.txt.gz"))
    assert found[["first", "second", "known_to_geo"]].to_numpy().tolist() == [["GSM103", "GSM209", True]]


def test_same_file_ignores_compression(tmp_path):
    (tmp_path / "a.CEL").write_bytes(b"CEL" * 9999)
    (tmp_path / "b.CEL.gz").write_bytes(gzip.compress(b"CEL" * 9999))
    (tmp_path / "c.CEL").write_bytes(b"CEM" * 9999)
    assert countedtwice.same_file(tmp_path / "a.CEL", tmp_path / "b.CEL.gz")
    assert not countedtwice.same_file(tmp_path / "a.CEL", tmp_path / "c.CEL")


def test_command_line(tmp_path, capsys):
    assert main([str(FIRST), str(SECOND), "--out", str(tmp_path / "pairs.csv")]) == 1
    assert "39 of 42 samples" in capsys.readouterr().out
    assert len(pd.read_csv(tmp_path / "pairs.csv")) >= 39
    assert main([str(FIRST), str(SECOND), "--json"]) == 1
    assert len(json.loads(capsys.readouterr().out)) >= 39
    assert main([str(FIRST), "nowhere.csv"]) == 2
    assert "no file called" in capsys.readouterr().err


def test_command_line_is_quiet_about_unrelated_data(tmp_path, capsys):
    random_table(1, 9, "a").to_csv(tmp_path / "a.csv")
    random_table(2, 9, "b").to_csv(tmp_path / "b.tsv", sep="\t")
    assert main([str(tmp_path / "a.csv"), str(tmp_path / "b.tsv")]) == 0
    assert "No array appears in both" in capsys.readouterr().out


def test_published_tables_agree_with_each_other():
    screen = json.loads((ROOT / "results/screen.json").read_text())
    datasets, shared = pd.read_csv(ROOT / "results/datasets.csv"), pd.read_csv(ROOT / "results/shared_pairs.csv")
    flagged = pd.read_csv(ROOT / "results/flagged_sample_pairs.csv")
    assert (len(datasets), datasets.samples.sum()) == (screen["datasets"], screen["samples"])
    per = datasets.groupby("platform").size()
    assert (per * (per - 1) // 2).sum() == screen["dataset_pairs"]
    counts = flagged.groupby(flagged.series_a + "/" + flagged.series_b).size()
    assert shared.set_index("pair").shared.to_dict() == counts[counts > 1].to_dict()
    effect = pd.read_csv(ROOT / "results/effect_of_sharing.csv").query("role == 'primary'").set_index("model")
    splits = pd.read_csv(ROOT / "results/splits_infarction.csv")
    for model in ("logistic", "svm"):
        gap = (splits[f"true_{model}_seen"] - splits[f"true_{model}_unseen"]).mean()
        assert gap == pytest.approx(effect.difference[model], abs=0.005)  # the paper quotes a second set of 500 splits
