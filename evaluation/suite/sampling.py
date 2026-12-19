"""Reproducible samples ranked by sha256(seed NUL item_id)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .contract import SAMPLE_SCHEMA, ContractError


def ids_sha256(ids: list[str]) -> str:
    return hashlib.sha256("\n".join(ids).encode()).hexdigest()


def rank(ids: list[str], seed: str) -> list[str]:
    if len(set(ids)) != len(ids):
        raise ContractError("population contains duplicate item ids")
    return sorted(ids, key=lambda i: (hashlib.sha256(f"{seed}\0{i}".encode()).digest(), i))


def sample(population: list[str], n: int | None, seed: str, *, benchmark: str, benchmark_version: str,
           condition: str) -> dict:
    if n is not None and (n < 1 or n > len(population)):
        raise ContractError(f"n must be within 1..{len(population)}")
    chosen = rank(population, seed)[: n or len(population)]
    return {"schema": SAMPLE_SCHEMA, "benchmark": benchmark, "benchmark_version": benchmark_version,
            "condition": condition, "population": len(population),
            "population_sha256": ids_sha256(population), "seed": seed, "n": len(chosen),
            "item_ids": chosen, "sha256": ids_sha256(chosen)}


def load(path: Path) -> dict:
    s = json.loads(Path(path).read_text())
    if s.get("schema") != SAMPLE_SCHEMA:
        raise ContractError(f"{path}: not an {SAMPLE_SCHEMA} file")
    if ids_sha256(s["item_ids"]) != s["sha256"] or len(s["item_ids"]) != s["n"]:
        raise ContractError(f"{path}: item_ids do not match sha256 or n")
    if len(set(s["item_ids"])) != len(s["item_ids"]):
        raise ContractError(f"{path}: duplicate item ids")
    return s


def check_against(s: dict, population: list[str], benchmark: str, version: str, condition: str):
    """A sample is valid only for the same benchmark version, condition and population."""
    problems = []
    if (s["benchmark"], s["benchmark_version"], s["condition"]) != (benchmark, version, condition):
        problems.append("sample was drawn for a different benchmark, version or condition")
    if s.get("population") != len(population):
        problems.append("declared population size differs from the population")
    if s["population_sha256"] != ids_sha256(population):
        problems.append("population changed since the sample was drawn")
    if s["item_ids"] != rank(population, s["seed"])[: s["n"]]:
        problems.append("item_ids are not the seeded prefix of the population")
    if problems:
        raise ContractError("; ".join(problems))
