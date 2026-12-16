"""Pinned SGD dev reader, transitions, and model-visible input for D49."""

import hashlib
import json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen


HERE = Path(__file__).parent
LOCK = json.loads((HERE / "source.lock.json").read_text(encoding="utf-8"))
SHARDS = tuple(f"dev/dialogues_{i:03d}.json" for i in range(1, 21))
SCHEMA = "dev/schema.json"
ROOT = Path(".local/m4/sgd")
SEED = "D49-SGD-dev-v1"
QUOTAS = {"intent_changed": 3, "dontcare": 3, "categorical": 5, "noncategorical": 5}


def verify_bytes(path, content):
    expected = LOCK["files"][path]
    sha256 = hashlib.sha256(content).hexdigest()
    git_blob = hashlib.sha1(f"blob {len(content)}\0".encode() + content).hexdigest()
    if sha256 != expected["sha256"] or git_blob != expected["git_blob"]:
        raise ValueError(f"Hash does not match the locked source: {path}")


def fetch(root):
    base = "https://raw.githubusercontent.com/google-research-datasets/dstc8-schema-guided-dialogue"
    commit = LOCK["commit"]

    def fetch_one(path):
        output = root / path
        if output.exists():
            verify_bytes(path, output.read_bytes())
            return
        with urlopen(f"{base}/{commit}/{path}", timeout=30) as response:
            content = response.read()
        verify_bytes(path, content)
        output.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=output.parent, delete=False) as staged:
            temporary = Path(staged.name)
            try:
                staged.write(content)
                staged.close()
                temporary.replace(output)
            finally:
                temporary.unlink(missing_ok=True)

    with ThreadPoolExecutor(max_workers=6) as pool:
        for _ in pool.map(fetch_one, (*SHARDS, SCHEMA, "LICENSE.txt")):
            pass


def read_locked(root, path):
    content = (root / path).read_bytes()
    verify_bytes(path, content)
    return json.loads(content)


def load_schema(root):
    verify_bytes("LICENSE.txt", (root / "LICENSE.txt").read_bytes())
    services = read_locked(root, SCHEMA)
    return {service["service_name"]: service for service in services}


def dialogues(root):
    for shard in SHARDS:
        for dialogue in read_locked(root, shard):
            yield shard, dialogue


def utterances(dialogue, stop):
    return [
        {"speaker": turn["speaker"], "utterance": turn["utterance"]}
        for turn in dialogue["turns"][:stop]
    ]


def model_input(dialogue, turn, service):
    """Only the declared target service schema and verbatim observable prefix."""
    if not 0 <= turn < len(dialogue["turns"]) or dialogue["turns"][turn]["speaker"] != "USER":
        raise ValueError("An SGD step must be a real USER turn")
    slots = [
        {
            "name": slot["name"],
            "description": slot["description"],
            "is_categorical": slot["is_categorical"],
            **({"possible_values": slot["possible_values"]} if slot["is_categorical"] else {}),
        }
        for slot in service["slots"]
    ]
    return {
        "schema": {
            "service_name": service["service_name"],
            "description": service["description"],
            "slots": slots,
            "intents": [
                {"name": intent["name"], "description": intent["description"]}
                for intent in service["intents"]
            ],
        },
        "turns": utterances(dialogue, turn + 1),
    }


def output_value(value, categorical):
    return value.lower() if categorical else value


def transition_kind(before, after):
    if not before:
        return "added"
    if not after:
        return "lost"
    return "kept" if before & after else "changed"


def dontcare_kind(before, after):
    if "dontcare" in before:
        return "stays_dontcare" if "dontcare" in after else "from_dontcare"
    return "to_dontcare" if "dontcare" in after else "ordinary"


@dataclass(frozen=True)
class Field:
    name: str
    kind: str
    categorical: bool
    dontcare: str
    before: frozenset
    after: frozenset


@dataclass(frozen=True)
class Transition:
    shard: str
    dialogue_id: str
    service: str
    before_turn: int
    after_turn: int
    consecutive: bool
    before: dict
    after: dict
    fields: tuple

    @property
    def pointer(self):
        return {
            "shard": self.shard,
            "dialogue_id": self.dialogue_id,
            "service": self.service,
            "before_turn": self.before_turn,
            "after_turn": self.after_turn,
        }

    @property
    def key(self):
        return f"{self.dialogue_id}/{self.service}/{self.before_turn}-{self.after_turn}"

    @property
    def intent_changed(self):
        return self.before["active_intent"] != self.after["active_intent"]

    @property
    def requested_changed(self):
        return set(self.before["requested_slots"]) != set(self.after["requested_slots"])

    @property
    def kinds(self):
        return {field.kind for field in self.fields}

    @property
    def stratum(self):
        if {"changed", "kept"} <= self.kinds:
            return mixed_stratum(self)
        if self.kinds == {"kept"} and not self.intent_changed and not self.requested_changed:
            return "hold"
        return None


def mixed_stratum(transition):
    if transition.intent_changed:
        return "intent_changed"
    changed = [field for field in transition.fields if field.kind == "changed"]
    if any(field.dontcare != "ordinary" for field in changed):
        return "dontcare"
    if any(field.categorical for field in changed):
        return "categorical"
    return "noncategorical"


def compare_states(before, after, service):
    earlier = before["slot_values"]
    later = after["slot_values"]
    for slot in service["slots"]:
        name, categorical = slot["name"], slot["is_categorical"]
        a = frozenset(output_value(value, categorical) for value in earlier.get(name, []))
        b = frozenset(output_value(value, categorical) for value in later.get(name, []))
        if a or b:
            yield Field(name, transition_kind(a, b), categorical, dontcare_kind(a, b), a, b)


def user_frames(turn):
    frames = {frame["service"]: frame["state"] for frame in turn["frames"]}
    if len(frames) != len(turn["frames"]):
        raise ValueError("A USER turn has two frames for the same service")
    return frames


def transitions(shard, dialogue, schema):
    previous_user = {}
    last_by_service = {}
    for index, turn in enumerate(dialogue["turns"]):
        if turn["speaker"] != "USER":
            continue
        current = user_frames(turn)
        for service, after in current.items():
            if service not in last_by_service:
                continue
            before_turn, before = last_by_service[service]
            yield Transition(
                shard, dialogue["dialogue_id"], service, before_turn, index,
                service in previous_user, before, after,
                tuple(compare_states(before, after, schema[service])),
            )
        last_by_service.update({service: (index, state) for service, state in current.items()})
        previous_user = current


def rank(transition):
    return hashlib.sha256(f"{SEED}/{transition.key}".encode()).hexdigest()


def select_sample(all_transitions):
    by_stratum = {name: [] for name in (*QUOTAS, "hold")}
    for transition in all_transitions:
        if transition.consecutive and (group := transition.stratum) in by_stratum:
            by_stratum[group].append(transition)

    used = set()
    per_service = Counter()
    pairs = []
    for group, quota in QUOTAS.items():
        for _ in range(quota):
            mixed = min(
                (case for case in by_stratum[group] if case.dialogue_id not in used),
                key=lambda case: (per_service[case.service], rank(case), case.key),
            )
            used.add(mixed.dialogue_id)
            per_service[mixed.service] += 1
            pairs.append((group, mixed))

    result = []
    for group, mixed in pairs:
        control = min(
            (case for case in by_stratum["hold"]
             if case.service == mixed.service and case.dialogue_id not in used),
            key=lambda case: (rank(case), case.key),
        )
        used.add(control.dialogue_id)
        result.append({"stratum": group, "mixed": mixed.pointer, "hold": control.pointer})
    return {"source_commit": LOCK["commit"], "split": LOCK["split"], "seed": SEED, "pairs": result}


def frozen_sample():
    frozen = json.loads((HERE / "development.json").read_text(encoding="utf-8"))
    if frozen["source_commit"] != LOCK["commit"] or frozen["split"] != LOCK["split"]:
        raise ValueError("The dev sample and the source lock use different versions")
    return frozen


def sample_pointers(frozen):
    for pair in frozen["pairs"]:
        yield pair["stratum"], pair["mixed"]
        yield "hold", pair["hold"]


def sample_cases(all_transitions):
    frozen = frozen_sample()
    if select_sample(all_transitions) != frozen:
        raise ValueError("The published sample does not match the selection rule and the locked source")
    by_key = {case.key: case for case in all_transitions if case.consecutive}
    selected = {}
    for group, pointer in sample_pointers(frozen):
        key = pointer_key(pointer)
        selected[key] = (group, by_key[key])
    return selected


def pointer_key(pointer):
    return "{dialogue_id}/{service}/{before_turn}-{after_turn}".format(**pointer)
