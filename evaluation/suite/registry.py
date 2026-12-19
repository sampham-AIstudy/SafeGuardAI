"""Discover benchmark modules and the optional report and audit hooks."""

from __future__ import annotations

import importlib
import pkgutil
from pathlib import Path

from .contract import Benchmark, ContractError, DataContext, check_benchmark

SUITE = Path(__file__).resolve().parent
PROJECT = SUITE.parents[1]
DATA_ROOT = PROJECT / ".local" / "evaluation"


class Registry:
    def __init__(self, package: str = "evaluation.suite.benchmarks"):
        self.package = package
        self.benchmarks: dict[str, Benchmark] = {}
        self.errors: dict[str, str] = {}
        self._load()

    def _load(self):
        try:
            pkg = importlib.import_module(self.package)
        except ModuleNotFoundError as e:
            if e.name and self.package.startswith(e.name):
                return
            raise
        for info in pkgutil.iter_modules(pkg.__path__):
            if info.name.startswith("_") or info.name.startswith("test"):
                continue
            name = f"{self.package}.{info.name}"
            try:
                mod = importlib.import_module(name)
            except Exception as e:  # keep other benchmarks usable
                self.errors[info.name] = f"import failed: {type(e).__name__}: {e}"
                continue
            b = getattr(mod, "BENCHMARK", None)
            if b is None:
                continue
            problems = check_benchmark(b)
            if problems:
                self.errors[info.name] = "; ".join(problems)
                continue
            if b.id in self.benchmarks:
                self.errors[info.name] = f"duplicate benchmark id {b.id}"
                continue
            self.benchmarks[b.id] = b

    def get(self, bench_id: str) -> Benchmark:
        if bench_id not in self.benchmarks:
            known = ", ".join(sorted(self.benchmarks)) or "none"
            extra = f" ({self.errors[bench_id]})" if bench_id in self.errors else ""
            raise ContractError(f"unknown benchmark {bench_id}{extra}; registered: {known}")
        return self.benchmarks[bench_id]


def context(b: Benchmark, root: Path = DATA_ROOT) -> DataContext:
    cache = root / "cache" / b.id
    return DataContext(root=root, cache=cache, locked=frozenset(f.path for f in b.files))


def optional_hook(module: str, attr: str):
    """Return a callable from an optional team module, or None when it is absent."""
    try:
        mod = importlib.import_module(module)
    except ModuleNotFoundError as e:
        if e.name and module.startswith(e.name):
            return None
        raise
    fn = getattr(mod, attr, None)
    return fn if callable(fn) else None
