# EXP-018 role reader and updater

The [independent registration](../../docs/experiments/EXP-018-contextual-memory/dang-ky-vai.md) defines the inputs, outputs, intervention, and limits of interpretation. The reader considers only a request with two person-reference spans. It recognizes “A [có/đã] nhờ B” and “B được A nhờ”. A and B may be display names, first-person pronouns, or references in the public list in run.py. The reader leaves the entire proposition unresolved when several structures match or none match. This applies even where a Vietnamese reader can understand the intended meaning.

Match directly against the original accented text, ignoring case and allowing multiple spaces between words. Character offsets come from the match itself. When comparing two spans, normalize Unicode to NFC, case, and whitespace. The EXP-015 reader resolves the roles of codes or dates in documents using a copy with the diacritics removed. Here both roles are people and diacritics help distinguish proper names. The development examples reuse the examples published in the registration.

The updater uses only an explanation that replies directly to the exact S version. Its interface accepts I, which contributes no evidence. Q can name a role explicitly or explain a uniquely matching span. An identity already supported at S retains S as its source. If Q supplies an identity, cite both S and Q. Questions, alternatives, and some negation or speculation cues leave the result unchanged. An affirmative explanation that conflicts with a known identity resets that slot to unknown. Word lists and patterns are in run.py. Expressions outside these patterns may be missed or misread.

## Reproduce the development checks

Run from the repository root with Python 3 and use a new output path. The checks use nine public fictional cases. They cover two checkpoints, the source for each role, a snapshot of each branch, a matching pair after removing a passage, and whether changing the Q target leaves the reading of S unchanged.

```sh
python3 -m unittest -v experiments.exp018.test_run
python3 -m experiments.exp018.run --input experiments/exp018/dev.json --output /tmp/exp018-dev-new.json
sha256sum /tmp/exp018-dev-new.json
```

SHA-256 đầu ra dev tại lần khóa là `7d55db58e1a0986b87684536879ccb10d7409d7b47c11fcb278baebdbe6a4893`. Chưa mở lô độc lập khi khóa mã.
