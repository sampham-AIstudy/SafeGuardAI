"""Chạy M2 chữ cục bộ trong Lab, tự lấy nguồn hoặc phát lại đầu vào S2 của M1."""

from functools import partial
from pathlib import Path

from experiments.m1.run import MODELS, argument_parser, run
from experiments.m2.pipeline import M2
from experiments.m2.replay import load_frozen


def main():
    parser = argument_parser(__doc__, allow_vision=False)
    parser.add_argument("--m1-trace", type=Path, help="Vết M1 JSONL kèm manifest.json cùng thư mục")
    args = parser.parse_args()
    if args.browser and not args.fixture_text:
        parser.error("--browser chỉ dùng cho fixture hư cấu.")
    if args.m1_trace and not args.inputs:
        parser.error("--m1-trace cần --inputs.")

    manifest = {"system": "M2", "mode": "autonomous"}
    frozen = None
    if args.m1_trace:
        try:
            frozen, provenance = load_frozen(args.inputs, args.m1_trace, *MODELS["text"][:2])
        except (OSError, ValueError, KeyError, TypeError) as error:
            parser.error(f"Không đọc được vết M1: {error}")
        manifest.update(mode="m1_replay", m1_replay=provenance)

    def pipeline_for_case(case):
        return M2 if frozen is None else partial(M2, frozen=frozen[case])

    run(args, pipeline=M2, pipeline_for_case=pipeline_for_case, extra_manifest=manifest,
        extra_sources=[Path(__file__), Path(__file__).with_name("pipeline.py"),
                       Path(__file__).with_name("replay.py")])


if __name__ == "__main__":
    main()
