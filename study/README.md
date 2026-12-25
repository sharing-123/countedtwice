# The study behind the tool

| Folder | What is in it |
|---|---|
| [protocol.md](protocol.md) | The protocol in English, with every later change |
| [original](original) | The protocol as it was frozen, in Indonesian, with its SHA-256 hashes |
| [scripts](scripts) | The analysis scripts as they were run, with comments in Indonesian |
| [../results](../results) | The derived tables that the figures and the page are drawn from |

The hashes in [sha256.txt](original/sha256.txt) were recorded on 25 December 2026 at 02:28 UTC, before the external datasets were downloaded and before the primary analysis was run. Each line covers one file, so you can check the scripts yourself.

```bash
cd study/scripts && grep "\.py" ../original/sha256.txt | sha256sum -c
```

## Which script does what

| Script | Purpose |
|---|---|
| `01`, `03`, `03b`, `04`, `05` | Preliminary work on 30 datasets, before the protocol was frozen |
| `02_daftar_eksternal.py`, `07_unduh.py` | List the external datasets in GEO and download them |
| `09_pindai.py`, `10_konfirmasi.py` | Screen every pair of datasets and compare raw files |
| `06_kunci.py`, `08_ik_dosis.py` | The primary comparison, its confidence interval and partial sharing |
| `11_md5_lengkap.py`, `16_awalan.py` | Compare more raw files, in full or by their first 192 KB |
| `13_doppel.py` | The doppelgangR method, rewritten in Python |
| `14_replikasi.py` | The same comparison in three other pairs |
| `25_rekaman_gsm.py`, `26_relasi_sampel.py` | Look for reuse notes in the GEO sample records |

The scripts expect the GEO series matrix files in `../data` and `ekst`. Those are large and are not stored here. `geo.py` differs from the version that was run in one line, the path to that folder.

## The tables

| File | One row is |
|---|---|
| `datasets.csv` | one of the 203 datasets |
| `shared_pairs.csv` | one of the six pairs of datasets that share arrays |
| `flagged_sample_pairs.csv` | one pair of samples with a score of 2 or more |
| `effect_of_sharing.csv` | one model in one pair, with its AUC and confidence interval |
| `splits_*.csv` | one of 500 random splits |
| `partial_sharing.csv` | one proportion of shared samples |

`splits_infarction.csv` holds the first set of 500 splits. The means and confidence intervals in `effect_of_sharing.csv` come from a second set, so the two differ slightly.

A reading of later articles that use the affected pairs is still being checked by two reviewers and is not part of this repository.
