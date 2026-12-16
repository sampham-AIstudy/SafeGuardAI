# EXP-002 · Evidence retrieval prototype

Research prototype described in the [plan](../../docs/experiments/EXP-002-hybrid-retrieval/plan.md). Run from the repository root on Linux with the network isolated. `--stage dev` reads the committed data in `dev/`. The two JSON Lines files follow the [fixture contract](../fixtures/exp002/README.md).

```sh
py=.local/exp002-probe/.pixi/envs/default/bin/python
unshare --user --map-root-user --net -- "$py" -B -m unittest experiments.exp002.test_exp002 -q
TOKENIZERS_PARALLELISM=false OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 \
  unshare --user --map-root-user --net -- "$py" -B -m experiments.exp002.run --stage dev
```

The model, tokenizer, and environment are in `.local/exp002-probe/`, as recorded in the [preflight report](../../docs/topics/representation/exp002-technical-options.md#tiền-kiểm-cục-bộ). The program checks both SHA-256 hashes before loading the E5 session. Each branch runs in a separate process to measure peak RSS. The child receives observed facts on stdin, and the parent joins the labels for scoring.

Use `--stage test --reviewed-plan <commit-được-Reviewer-chấp-nhận>` only when the exact plan revision has been accepted, both scoring files have been committed, and the [log](../../docs/experiments/EXP-002-hybrid-retrieval/log.md) records the registered parameter digest. The operator checks the acceptance record. The program verifies the plan blob, log, and both Git paths before reading the scoring files. Get the digest without reading fixtures with `python3 -B -m experiments.exp002.run --print-parameter-digest`.

The JSON output reports aggregate and four-cell results for `K=1,3,5,10`. The main branches are `typed`, `vector`, and `hybrid`. The additional `route` control selects exactly one of the two single-method branches based on whether it extracted a recipient key. Per-case cost includes the prefix snapshot, representation, ranking, and verification for that `K`. The runner reports RSS, startup time, total runtime, and the number of token-truncated passages per process.
