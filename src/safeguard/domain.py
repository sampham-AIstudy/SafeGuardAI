"""Canonical event, evidence, assessment, and warning contracts."""

from dataclasses import asdict, dataclass
from hashlib import sha256
import json
import re


MAX_PART_BYTES = 4 * 1024 * 1024
MAX_EVENT_BYTES = 8 * 1024 * 1024
MAX_TEXT_BYTES = 32 * 1024
_IDS = re.compile(r"[A-Za-z0-9_.:-]{1,128}", re.ASCII)
_PART_KINDS = frozenset({"text", "file", "image", "audio", "video"})
_RELATION_KINDS = frozenset({"reply_to", "quotes", "forwards"})
MAX_RELATIONS = 8


def validate_id(value):
    if type(value) is not str or not _IDS.fullmatch(value):
        raise ValueError("invalid_identifier")


@dataclass(frozen=True, slots=True)
class Scope:
    tenant: str
    source: str
    account: str
    conversation: str

    def __post_init__(self):
        for component in (self.tenant, self.source, self.account, self.conversation):
            validate_id(component)


@dataclass(frozen=True, slots=True)
class EgressPolicy:
    """Data classes an operator permits for conversation assessment by a named recipient."""

    recipient: str
    kinds: frozenset[str] = frozenset({"text"})
    allow_outgoing: bool = False
    allow_image: bool = False
    allow_labels: bool = False

    def __post_init__(self):
        validate_id(self.recipient)
        if (type(self.kinds) is not frozenset or not self.kinds or not self.kinds.issubset(_PART_KINDS)
                or any(type(flag) is not bool for flag in (self.allow_outgoing, self.allow_image, self.allow_labels))):
            raise ValueError("invalid_egress_policy")


@dataclass(frozen=True, slots=True)
class Part:
    id: str
    kind: str
    body: str | bytes | None = None
    media_type: str | None = None
    availability: str = "available"
    label: str | None = None

    def __post_init__(self):
        validate_id(self.id)
        if type(self.kind) is not str or self.kind not in _PART_KINDS:
            raise ValueError("invalid_part_kind")
        if self.availability not in ("available", "pending", "unavailable"):
            raise ValueError("invalid_availability")
        if self.media_type is not None and (
            type(self.media_type) is not str or not re.fullmatch(r"[a-zA-Z0-9.+-]+/[a-zA-Z0-9.+-]+", self.media_type)
            or len(self.media_type) > 127
        ):
            raise ValueError("invalid_media_type")
        if self.label is not None and (
            type(self.label) is not str or len(self.label.encode("utf-8")) > 256
            or any(ord(character) < 32 for character in self.label)
        ):
            raise ValueError("invalid_part_label")
        if self.kind == "text":
            if self.availability != "available" or type(self.body) is not str:
                raise ValueError("invalid_text")
            if len(self.body.encode("utf-8")) > MAX_TEXT_BYTES:
                raise ValueError("text_limit")
        elif self.availability == "available":
            if type(self.body) is not bytes or len(self.body) > MAX_PART_BYTES:
                raise ValueError("invalid_asset")
        elif self.body is not None:
            raise ValueError("unexpected_part_body")


@dataclass(frozen=True, slots=True)
class Relation:
    """An application-provided structural link: reply_to or quotes an earlier message, or forwards.

    It states conversation structure inside the scope. It says nothing about transactions or truth.
    """

    kind: str
    message_id: str | None = None

    def __post_init__(self):
        if type(self.kind) is not str or self.kind not in _RELATION_KINDS:
            raise ValueError("invalid_relation")
        if self.kind == "forwards":
            if self.message_id is not None:
                raise ValueError("invalid_relation")
        else:
            validate_id(self.message_id)


@dataclass(frozen=True, slots=True)
class Event:
    id: str
    kind: str
    message_id: str
    revision: int
    actor: str = ""
    direction: str = "incoming"
    parts: tuple[Part, ...] = ()
    occurred_at: str | None = None
    relations: tuple[Relation, ...] = ()

    def __post_init__(self):
        validate_id(self.id)
        if (type(self.relations) is not tuple or len(self.relations) > MAX_RELATIONS
                or any(type(item) is not Relation for item in self.relations)
                or len(set(self.relations)) != len(self.relations)
                or any(item.message_id == self.message_id for item in self.relations)
                or self.relations and self.kind != "upsert"):
            raise ValueError("invalid_relations")
        validate_id(self.message_id)
        if self.actor:
            validate_id(self.actor)
        if type(self.actor) is not str or self.direction not in ("incoming", "outgoing"):
            raise ValueError("invalid_actor_or_direction")
        if type(self.revision) is not int or not 0 < self.revision < 2**63:
            raise ValueError("invalid_revision")
        if self.occurred_at is not None and (
            type(self.occurred_at) is not str
            or len(self.occurred_at) > 40
            or not re.fullmatch(r"[0-9T:Z.+-]+", self.occurred_at)
        ):
            raise ValueError("invalid_time")
        if type(self.parts) is not tuple or len(self.parts) > 16 or any(type(part) is not Part for part in self.parts):
            raise ValueError("invalid_parts")
        if len({part.id for part in self.parts}) != len(self.parts):
            raise ValueError("duplicate_part")
        if self.kind == "upsert":
            if not self.actor:
                raise ValueError("actor_required")
        elif self.kind == "delete":
            if self.parts:
                raise ValueError("unexpected_parts")
        elif self.kind == "resolve":
            if len(self.parts) != 1 or self.parts[0].kind == "text" or self.parts[0].availability == "pending":
                raise ValueError("invalid_resolution")
        else:
            raise ValueError("invalid_event_kind")
        size = sum(
            len(part.body.encode("utf-8") if type(part.body) is str else part.body)
            for part in self.parts if part.body is not None
        )
        if size > MAX_EVENT_BYTES:
            raise ValueError("event_limit")


@dataclass(frozen=True, slots=True)
class Receipt:
    event_id: str
    position: int | None
    job_id: str | None
    disposition: str


@dataclass(frozen=True, slots=True)
class Job:
    id: str
    scope: Scope
    position: int
    generation: int
    attempt: int


@dataclass(frozen=True, slots=True)
class Observation:
    position: int
    message_id: str
    revision: int
    actor: str
    direction: str
    parts: tuple[Part, ...]
    relations: tuple[Relation, ...] = ()


@dataclass(frozen=True, slots=True)
class EvidenceRef:
    message_id: str
    revision: int
    part_id: str
    locator: str = ""


def projection_digest(refs):
    packed = json.dumps([(ref.message_id, ref.revision, ref.part_id, ref.locator) for ref in refs],
                        separators=(",", ":")).encode()
    return sha256(packed).hexdigest()


@dataclass(frozen=True, slots=True)
class Claim:
    code: str
    actor: str
    object: str
    refs: tuple[EvidenceRef, ...]
    detail: str = ""


@dataclass(frozen=True, slots=True)
class EvidenceRecord:
    ref: EvidenceRef
    processor: str
    recipe: str
    digest: str
    value: str


@dataclass(frozen=True, slots=True)
class Assessment:
    status: str
    code: str
    claims: tuple[Claim, ...] = ()
    counter: tuple[Claim, ...] = ()
    coverage: tuple[str, ...] = ()
    provenance: tuple[str, ...] = ()
    evidence: tuple[EvidenceRecord, ...] = ()


@dataclass(frozen=True, slots=True)
class Notice:
    id: str
    version: int
    claims: tuple[Claim, ...]


@dataclass(frozen=True, slots=True)
class NoticeProposal:
    expected_version: int
    action: str
    notice_id: str
    claims: tuple[Claim, ...] = ()
    reason: str = ""


@dataclass(frozen=True, slots=True)
class Change:
    position: int
    notice_id: str
    version: int
    action: str
    claims: tuple[Claim, ...]
    reason: str


@dataclass(frozen=True, slots=True)
class Feed:
    changes: tuple[Change, ...]
    next_position: int
    reset: bool
    active: tuple[Notice, ...]


@dataclass(frozen=True, slots=True)
class JobStatus:
    id: str
    state: str
    position: int
    assessment: Assessment | None = None


class StoreError(RuntimeError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


def event_digest(event: Event) -> str:
    """Fingerprint the immutable canonical command independently of its delivery ID."""
    parts = []
    for part in event.parts:
        data = part.body.encode("utf-8") if type(part.body) is str else part.body
        identity = (part.id, part.kind, part.availability, part.media_type,
                    None if data is None else sha256(data).hexdigest())
        parts.append(identity if part.label is None else (*identity, part.label))
    command = (1, event.kind, event.message_id, event.revision, event.actor, event.direction,
               event.occurred_at, parts)
    if event.relations:
        # Absent relations keep the original digest, so earlier receipts and retries stay valid.
        command = (*command, [(item.kind, item.message_id) for item in event.relations])
    return sha256(json.dumps(command, ensure_ascii=True, separators=(",", ":")).encode("ascii")).hexdigest()


def claims_from_dict(records):
    return tuple(Claim(record["code"], record["actor"], record["object"],
                       tuple(EvidenceRef(**ref) for ref in record["refs"]), record.get("detail", ""))
                 for record in records)


def encode_assessment(assessment: Assessment) -> str:
    return json.dumps(asdict(assessment), ensure_ascii=False, separators=(",", ":"))


def decode_assessment(encoded: str) -> Assessment:
    record = json.loads(encoded)
    evidence = tuple(
        EvidenceRecord(EvidenceRef(**item["ref"]), item["processor"], item["recipe"],
                       item["digest"], item["value"])
        for item in record.get("evidence", ())
    )
    return Assessment(record["status"], record["code"], claims_from_dict(record["claims"]),
                      claims_from_dict(record["counter"]), tuple(record["coverage"]),
                      tuple(record["provenance"]), evidence)
