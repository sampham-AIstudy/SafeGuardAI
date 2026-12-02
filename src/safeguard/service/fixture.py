"""Authored deterministic decision behavior for the synthetic integration profile."""

from safeguard.decisions import Box, BoxAnswer, BoxCoordinates, Choice, ChoiceAnswer
from safeguard.decisions import DecisionResult, Noul, NoulAnswer, Score, ScoreAnswer


class FixtureDecisions:
    """Exercise the typed harness and service lifecycle with known case labels."""

    external_recipient = None

    def evaluate(self, batch, *, timeout):
        rows = batch.state.get("evidence", ())
        risk_rows = [
            row for row in rows
            if "fixture payment request" in row["content"].casefold()
            or "fixture-remote-payment" in row["content"].casefold()
        ]
        rebuttal_rows = [row for row in rows if "fixture correction confirmed" in row["content"].casefold()]
        route_rows = batch.state.get("available_processing", ())
        supported_readers = {"text", "pdf-text", "image-ocr", "voice-transcript", "video-transcript"}
        routes, readers = [], {}
        for row in route_rows:
            candidate = row["candidate"]
            if row.get("processor") in supported_readers:
                routes.append(candidate)
            for processor_key, processor in row.get("processors", {}).items():
                if processor in supported_readers:
                    routes.append(candidate)
                    readers[f"processor-{candidate}"] = processor_key
                    break
        answers = {}
        for name, question in batch.questions.items():
            if isinstance(question, Noul):
                affirmative = (
                    (name in ("risk", "support-1") and risk_rows and not rebuttal_rows)
                    or (name.startswith("rebuttal-") and rebuttal_rows)
                    or (name.startswith("source-check-1-") and risk_rows
                        and name.rsplit("-", 1)[1] == risk_rows[0]["id"] and not rebuttal_rows)
                )
                answers[name] = NoulAnswer(.95 if affirmative else .05)
            elif isinstance(question, Choice):
                selected = "supported" if name.startswith("verify-") else "none"
                if name == "claim-1" and risk_rows and not rebuttal_rows:
                    selected = risk_rows[0]["id"]
                if name == "route" and routes and not risk_rows:
                    selected = routes[0]
                if name in readers:
                    selected = readers[name]
                if name.startswith("counter-") and rebuttal_rows and rebuttal_rows[0]["id"] in question.criteria:
                    selected = rebuttal_rows[0]["id"]
                if name.startswith("status-"):
                    confirms = any(row["id"] == name.removeprefix("status-") for row in rebuttal_rows)
                    selected = "confirms_cancellation" if confirms else "unrelated"
                answers[name] = ChoiceAnswer(selected, 1, {
                    option: float(option == selected) for option in question.criteria
                })
            elif isinstance(question, Score):
                legend = {str(i): text for i, text in enumerate(question.criteria)}
                selected = len(legend) - 1 if risk_rows else 0
                answers[name] = ScoreAnswer(float(selected), 1, legend, {
                    level: float(int(level) == selected) for level in legend
                })
            elif isinstance(question, Box):
                answers[name] = BoxAnswer(BoxCoordinates(.1, .4, .1, .4), 1)
        return DecisionResult("ok", answers=answers, provider="authored_fixture")
