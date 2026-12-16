"""Run text-only M2 locally in Lab with its own retrieval or replayed M1 inputs to S2."""

from functools import partial
from pathlib import Path

from experiments.m1.run import MODELS, argument_parser, run
from experiments.m2.pipeline import M2
from experiments.m2.replay import load_frozen


def main():
    parser = argument_parser(__doc__, allow_vision=False)
    parser.add_argument("--m1-trace", type=Path, help="M1 JSONL trace with manifest.json in the same directory")
    args = parser.parse_args()
    if args.browser and not args.fixture_text:
        parser.error("--browser is only available for fictional fixtures.")
    if args.m1_trace and not args.inputs:
        parser.error("--m1-trace requires --inputs.")

    manifest = {"system": "M2", "mode": "autonomous"}
    frozen = None
    if args.m1_trace:
        try:
            frozen, provenance = load_frozen(args.inputs, args.m1_trace, *MODELS["text"][:2])
        except (OSError, ValueError, KeyError, TypeError) as error:
            parser.error(f"Could not read the M1 trace: {error}")
        manifest.update(mode="m1_replay", m1_replay=provenance)

    def pipeline_for_case(case):
        return M2 if frozen is None else partial(M2, frozen=frozen[case])

    run(args, pipeline=M2, pipeline_for_case=pipeline_for_case, extra_manifest=manifest,
        extra_sources=[Path(__file__), Path(__file__).with_name("pipeline.py"),
                       Path(__file__).with_name("replay.py")])


if __name__ == "__main__":
    main()
