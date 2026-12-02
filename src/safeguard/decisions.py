"""Bounded semantic decision port. The caller authorizes and projects every input."""

from dataclasses import dataclass, field
from collections.abc import Callable
from typing import Literal, Protocol


@dataclass(frozen=True, slots=True)
class Choice:
    instructions: str
    criteria: dict[str, str]


@dataclass(frozen=True, slots=True)
class Score:
    instructions: str
    criteria: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Noul:
    instructions: str


@dataclass(frozen=True, slots=True)
class Box:
    instructions: str


type Question = Choice | Score | Noul | Box


@dataclass(frozen=True, slots=True)
class AssetRef:
    """Only an explicit reference in projected state can expand into an image."""

    key: str


@dataclass(frozen=True, slots=True)
class ProjectedAsset:
    """Top-down RGB8 pixels from an authorized, upright, normalized view."""

    key: str
    width: int
    height: int
    rgb: bytes = field(repr=False)


type StateValue = (str | int | float | bool | None | AssetRef |
                   list[StateValue] | dict[str, StateValue])


@dataclass(frozen=True, slots=True)
class DecisionBatch:
    state: str | AssetRef | list[StateValue] | dict[str, StateValue]
    questions: dict[str, Question]
    assets: tuple[ProjectedAsset, ...] = ()


@dataclass(frozen=True, slots=True)
class ChoiceAnswer:
    choice: str
    confidence: float
    probabilities: dict[str, float]


@dataclass(frozen=True, slots=True)
class ScoreAnswer:
    score: float
    confidence: float
    legend: dict[str, str]
    probabilities: dict[str, float]


@dataclass(frozen=True, slots=True)
class NoulAnswer:
    noul: float


@dataclass(frozen=True, slots=True)
class BoxCoordinates:
    top: float
    bottom: float
    left: float
    right: float


@dataclass(frozen=True, slots=True)
class BoxAnswer:
    box: BoxCoordinates
    confidence: float | None


type Answer = ChoiceAnswer | ScoreAnswer | NoulAnswer | BoxAnswer


@dataclass(frozen=True, slots=True)
class Usage:
    input_tokens: int | None = None
    output_tokens: int | None = None


type DecisionStatus = Literal[
    "ok", "invalid_request", "limit_exceeded", "images_denied", "budget_denied", "egress_denied",
    "timeout", "unavailable", "rate_limited", "overloaded", "authentication_error",
    "billing_error", "request_rejected", "malformed_response", "model_mismatch",
    "accounting_error", "closed",
]


@dataclass(frozen=True, slots=True)
class DecisionResult:
    status: DecisionStatus
    answers: dict[str, Answer] = field(default_factory=dict)
    usage: Usage = field(default_factory=Usage)
    attempted: bool = False
    requested_model: str | None = None
    returned_model: str | None = None
    request_sha256: str | None = None
    provider: str | None = None
    http_status: int | None = None


class DecisionPort(Protocol):
    external_recipient: str | None

    def evaluate(self, batch: DecisionBatch, *, timeout: float) -> DecisionResult: ...


class ExternalDecisionPort(DecisionPort, Protocol):
    def evaluate_for_scope(
        self, batch: DecisionBatch, *, timeout: float, permit: Callable[[str], bool],
    ) -> DecisionResult: ...
