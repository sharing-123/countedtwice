"""Reading two expression tables and matching their samples."""

import gzip
import hashlib
import re
import shutil
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

CACHE = Path.home() / ".cache" / "countedtwice"
GEO = "https://ftp.ncbi.nlm.nih.gov/geo/series/{stub}nnn/{series}/matrix/{name}"
SAME, LOOK, SIMILAR = 6.0, 2.0, 0.9


class CountedTwiceError(ValueError):
    """The two tables cannot be compared."""


def _open(path):
    path = Path(path)
    with path.open("rb") as f:
        packed = f.read(2) == b"\x1f\x8b"
    return gzip.open(path, "rb") if packed else path.open("rb")


def _download(series):
    name = f"{series}_series_matrix.txt.gz"
    path = CACHE / name
    if not path.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        part = path.with_suffix(".part")
        url = GEO.format(stub=series[:-3], series=series, name=name)
        try:
            with urllib.request.urlopen(url, timeout=60) as answer, part.open("wb") as out:
                shutil.copyfileobj(answer, out)
        except OSError as error:
            part.unlink(missing_ok=True)
            raise CountedTwiceError(f"could not download {series} from GEO: {error}") from error
        part.replace(path)
    return path


def read(source):
    """Return a table with one row per probe and one column per sample.

    `source` is a GEO accession such as "GSE71226", a GEO series matrix file, or a CSV or TSV
    file whose first column names the probe or gene. Files may be gzipped. For GEO data the
    links that GEO itself holds between samples are kept in `table.attrs["relations"]`.
    """
    source = str(source)
    if re.fullmatch(r"GSE\d+", source):
        source = _download(source)
    elif not Path(source).exists():
        raise CountedTwiceError(f"there is no file called {source}")
    samples, relations = [], {}
    with _open(source) as f:
        first = f.readline()
        if first.startswith(b"!"):
            for raw in f:
                if raw.startswith(b"!series_matrix_table_begin"):
                    break
                key, *cells = raw.decode("utf-8", "replace").rstrip("\r\n").split("\t")
                cells = [c.strip('"') for c in cells]
                if key == "!Sample_geo_accession":
                    samples = cells
                elif key == "!Sample_relation":
                    for sample, cell in zip(samples, cells, strict=False):
                        if "eanaly" in cell:
                            relations.setdefault(sample, set()).update(re.findall(r"GSM\d+", cell))
            table = pd.read_csv(f, sep="\t", index_col=0, comment="!", low_memory=False)
        else:
            f.seek(0)
            table = pd.read_csv(f, sep="\t" if b"\t" in first else ",", index_col=0, low_memory=False)
    table = table.apply(pd.to_numeric, errors="coerce").dropna(axis=1, how="all").dropna()
    table.index = table.index.astype(str)
    table = table[~table.index.duplicated()]
    table.attrs["relations"] = relations
    return table


def _standard_ranks(table):
    ranks = table.rank().to_numpy()
    ranks = ranks - ranks.mean(axis=0)
    length = np.sqrt((ranks**2).sum(axis=0))
    return ranks / np.where(length > 0, length, 1)


def compare(first, second, score=LOOK):
    """Pair every sample of `second` with its twin in `first`, if it has one.

    The score is one minus the second-best Spearman correlation, divided by one minus the best.
    An ordinary sample resembles several others about equally, so its score is close to 1.
    Only pairs that are each other's best match and reach `score` are returned.
    """
    shared = first.index.intersection(second.index)
    if len(shared) < 1000:
        raise CountedTwiceError(
            f"the tables have only {len(shared)} row names in common, and at least 1,000 are needed. "
            "Were they measured on the same platform?"
        )
    if min(first.shape[1], second.shape[1]) < 3:
        raise CountedTwiceError("each table needs at least three samples")
    r = _standard_ranks(first.loc[shared]).T @ _standard_ranks(second.loc[shared])
    columns = np.arange(r.shape[1])
    partner = r.argmax(axis=0)
    mutual = r.argmax(axis=1)[partner] == columns
    best = r[partner, columns]
    r[partner, columns] = -1
    value = (1 - r.max(axis=0)) / (np.clip(1 - best, 0, None) + 1e-6)
    pairs = pd.DataFrame(
        {"first": first.columns[partner], "second": second.columns, "correlation": best.round(4), "score": value.round(1)}
    )
    sure = (value >= SAME) & (best >= SIMILAR)
    pairs["verdict"] = np.where(sure, "same array", "look closer")
    links = [first.attrs.get("relations", {}), second.attrs.get("relations", {})]
    pairs["known_to_geo"] = [
        a == b or b in links[0].get(a, ()) or a in links[1].get(b, ())
        for a, b in zip(pairs["first"], pairs["second"], strict=True)
    ]
    pairs = pairs[mutual & (value >= score)]
    return pairs.sort_values(["score", "second"], ascending=[False, True], ignore_index=True)


def same_file(first, second):
    """True when two raw files, such as CEL files, hold the same bytes once decompressed."""

    def digest(path):
        total = hashlib.sha256()
        with _open(path) as f:
            for block in iter(lambda: f.read(1 << 20), b""):
                total.update(block)
        return total.digest()

    return digest(first) == digest(second)
