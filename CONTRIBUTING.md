# Contributing

## Report a pair of datasets

Open an issue with the two accession numbers, the output of `countedtwice A B` and what the two series pages and sample records say about reuse. Please check the original articles as well. Many groups explain the reuse there, and we want to describe it fairly.

Write "the two records hold the same array". We do not guess at reasons.

## Change the code

```bash
git clone https://github.com/sharing-123/countedtwice
cd countedtwice
pip install -e ".[test]"
pytest
```

A change to the score or its limits needs a test that shows what it improves. The files in `study/original` and `study/scripts` are kept as they were run, so please leave them alone.
