# registry/shards/

One CSV per writer and round (`shard-R<round>-<writer>.csv`, same columns as `../results.csv`). The registry-clerk merges shards into `results.csv` and regenerates `RESULTS_REGISTRY.md`. Shards are never edited after the merge.
