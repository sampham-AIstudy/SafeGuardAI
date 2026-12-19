"""Identity of the scoring code that actually executes, independent of its declared name.

A scorer name such as ``technical/1`` is a claim. This module derives a digest from the
objects that would run: the ``score`` attribute as currently bound on the benchmark object,
and everything reachable from it that can change a result: bytecode, constants, default
arguments, closure cells, referenced functions and classes, and simple module-level values
such as normalization tables or regular expressions.

The digest is taken at prepare, again immediately before and after ``score()`` runs, and
compared before a pairing. An in-memory replacement of ``score`` or of a referenced helper,
or an on-disk edit of a function body, changes it. Line numbers, file paths, comments and
data loaded at run time do not.

Limits are stated in CONTRACT.md section 3: native code is identified only by name and
library version, mutable instance state is not hashed, and a helper reached only through a
dynamic lookup (``getattr`` with a computed string) is not followed.
"""

from __future__ import annotations

import builtins
import dataclasses
import functools
import hashlib
import importlib.util
import re
import sys
import sysconfig
import types
from pathlib import Path

SCHEME = "code-graph/1"
_STDLIB = Path(sysconfig.get_paths()["stdlib"]).resolve()
_MAX_ITEMS = 50_000
_SIMPLE = (type(None), bool, int, float, complex, str, bytes)


def _is_external(module_name: str | None) -> bool:
    """Standard library, builtins and third-party packages are identified by name and version only."""
    if not module_name:
        return True
    if module_name in sys.builtin_module_names or module_name == "builtins":
        return True
    mod = sys.modules.get(module_name.split(".")[0])
    file = getattr(mod, "__file__", None)
    if file is None:
        return module_name.split(".")[0] in sys.stdlib_module_names
    path = Path(file).resolve()
    return "site-packages" in path.parts or path.is_relative_to(_STDLIB)


def _version(module_name: str) -> str:
    top = sys.modules.get((module_name or "").split(".")[0])
    return str(getattr(top, "__version__", "")) if top else ""


class _Walker:
    def __init__(self):
        self.out: list[str] = []
        self.seen: dict[int, int] = {}
        self.keep: list[object] = []  # keep ids stable while walking
        self.modules: dict[str, str] = {}
        self.items = 0

    def emit(self, *parts):
        self.out.append("\x1f".join(str(p) for p in parts))

    def _mark(self, obj) -> bool:
        k = id(obj)
        if k in self.seen:
            self.emit("ref", self.seen[k])
            return True
        self.seen[k] = len(self.seen)
        self.keep.append(obj)
        return False

    def _module_file(self, mod):
        name = getattr(mod, "__name__", "")
        file = getattr(mod, "__file__", None)
        if file and not _is_external(name) and name not in self.modules:
            try:
                self.modules[name] = hashlib.sha256(Path(file).read_bytes()).hexdigest()
            except OSError:
                self.modules[name] = "unreadable"

    # --- values -------------------------------------------------------------------------
    def value(self, v, depth=0):
        self.items += 1
        if self.items > _MAX_ITEMS:
            raise ValueError("scorer graph too large to identify")
        if isinstance(v, _SIMPLE):
            self.emit("v", type(v).__name__, repr(v))
        elif isinstance(v, re.Pattern):
            self.emit("re", repr(v.pattern), v.flags)
        elif isinstance(v, (types.FunctionType, types.MethodType, functools.partial,
                            staticmethod, classmethod, property, types.BuiltinFunctionType,
                            types.MethodDescriptorType, types.WrapperDescriptorType)) \
                or hasattr(v, "__wrapped__"):
            self.callable(v)
        elif isinstance(v, type):
            self.cls(v)
        elif isinstance(v, types.ModuleType):
            self.emit("module", v.__name__, _version(v.__name__))
            self._module_file(v)
        elif isinstance(v, types.CodeType):
            self.code(v)
        elif isinstance(v, (tuple, list, frozenset, set)):
            if self._mark(v):
                return
            items = list(v)
            self.emit(type(v).__name__, len(items))
            if isinstance(v, (set, frozenset)):
                sub = []
                for x in items:
                    w = _Walker()
                    w.items = self.items
                    w.value(x, depth + 1)
                    self.items = w.items
                    sub.append("\x1e".join(w.out))
                for s in sorted(sub):
                    self.emit("el", hashlib.sha256(s.encode()).hexdigest())
            else:
                for x in items:
                    self.value(x, depth + 1)
        elif isinstance(v, dict):
            if self._mark(v):
                return
            self.emit("dict", len(v))
            for k in sorted(v, key=repr):
                self.value(k, depth + 1)
                self.value(v[k], depth + 1)
        elif dataclasses.is_dataclass(v) and getattr(type(v), "__dataclass_params__").frozen:
            if self._mark(v):
                return
            self.emit("dataclass", type(v).__module__, type(v).__qualname__)
            for f in dataclasses.fields(v):
                self.emit("field", f.name)
                self.value(getattr(v, f.name), depth + 1)
        else:
            # Other instances: identify the type and its code, never its mutable state.
            t = type(v)
            self.emit("instance", t.__module__, t.__qualname__)
            if not _is_external(t.__module__):
                self.cls(t)

    def cls(self, c: type):
        if self._mark(c):
            return
        self.emit("class", c.__module__, c.__qualname__)
        if _is_external(c.__module__):
            self.emit("ext", _version(c.__module__))
            return
        self._module_file(sys.modules.get(c.__module__))
        for base in c.__mro__[1:]:
            self.emit("base", base.__module__, base.__qualname__)
        for name in sorted(vars(c)):
            if name in ("__dict__", "__weakref__", "__doc__", "__module__", "__qualname__",
                        "__annotations__", "__dataclass_fields__", "__dataclass_params__",
                        "__match_args__", "__hash__"):
                continue
            self.emit("member", name)
            self.value(vars(c)[name])

    # --- code -------------------------------------------------------------------------
    def callable(self, f, owner=None, instance=None):
        if isinstance(f, types.MethodType):
            self.emit("method")
            self.value(f.__self__ if isinstance(f.__self__, type) else type(f.__self__))
            return self.callable(f.__func__, owner=type(f.__self__), instance=f.__self__)
        if isinstance(f, (staticmethod, classmethod)):
            self.emit(type(f).__name__)
            return self.callable(f.__func__, owner=owner)
        if isinstance(f, property):
            self.emit("property")
            for part in (f.fget, f.fset, f.fdel):
                self.value(part)
            return None
        if isinstance(f, functools.partial):
            if self._mark(f):
                return None
            self.emit("partial")
            self.value(f.func)
            self.value(f.args)
            self.value(f.keywords)
            return None
        if not isinstance(f, types.FunctionType):
            wrapped = getattr(f, "__wrapped__", None)
            if wrapped is not None:
                self.emit("wrapper", type(f).__qualname__)
                return self.value(wrapped)
            mod = getattr(f, "__module__", None) or getattr(getattr(f, "__objclass__", None), "__module__", "")
            self.emit("native", mod, getattr(f, "__qualname__", repr(f)), _version(mod))
            return None
        if self._mark(f):
            return None
        self.emit("function", f.__module__, f.__qualname__)
        if _is_external(f.__module__):
            self.emit("ext", _version(f.__module__))
            return None
        self._module_file(sys.modules.get(f.__module__))
        self.code(f.__code__)
        self.emit("defaults")
        self.value(f.__defaults__)
        self.value(f.__kwdefaults__)
        self.emit("closure")
        for cell in f.__closure__ or ():
            try:
                self.value(cell.cell_contents)
            except ValueError:
                self.emit("empty-cell")
        self._names(f, owner, instance)
        return None

    def code(self, co: types.CodeType):
        self.emit("code", co.co_argcount, co.co_posonlyargcount, co.co_kwonlyargcount, co.co_flags,
                  ",".join(co.co_names), ",".join(co.co_varnames), ",".join(co.co_freevars),
                  ",".join(co.co_cellvars), co.co_code.hex())
        for c in co.co_consts:
            self.value(c)

    def _names(self, f, owner, instance):
        names: list[str] = []

        def collect(co):
            names.extend(co.co_names)
            for c in co.co_consts:
                if isinstance(c, types.CodeType):
                    collect(c)
        collect(f.__code__)
        g = f.__globals__
        modules = [g[n] for n in dict.fromkeys(names) if isinstance(g.get(n), types.ModuleType)]
        for n in dict.fromkeys(names):
            if n in g:
                self.emit("global", n)
                self.value(g[n])
            elif hasattr(builtins, n):
                self.emit("builtin", n)
            for m in modules:
                if not _is_external(m.__name__) and n in vars(m):
                    self.emit("attr", m.__name__, n)
                    self.value(vars(m)[n])
            if instance is not None:
                d = getattr(instance, "__dict__", {})
                if n in d and callable(d[n]):  # patched methods; data attributes are state
                    self.emit("instance-attr", n)
                    self.value(d[n])
            if owner is not None and not _is_external(owner.__module__):
                for k in owner.__mro__:
                    if n in vars(k) and not _is_external(k.__module__):
                        self.emit("owner-attr", k.__qualname__, n)
                        self.value(vars(k)[n])
                        break


def scorer_identity(benchmark) -> dict:
    """Digest of the executable scorer currently bound on ``benchmark`` (see module docstring)."""
    w = _Walker()
    entry = getattr(benchmark, "score")
    w.emit("entry", type(benchmark).__module__, type(benchmark).__qualname__)
    patched = "score" in getattr(benchmark, "__dict__", {})
    w.emit("bound", "instance" if patched else "class")
    w.callable(entry, owner=type(benchmark), instance=benchmark)
    w.emit("class-of-benchmark")
    w.value(type(benchmark))
    blob = "\x1e".join(w.out).encode()
    return {
        "scheme": SCHEME,
        "digest": hashlib.sha256(blob).hexdigest(),
        "python_magic": importlib.util.MAGIC_NUMBER.hex(),
        "entry": f"{type(benchmark).__module__}.{type(benchmark).__qualname__}.score",
        "entry_bound_on_instance": patched,
        "modules": dict(sorted(w.modules.items())),
    }


def same(a: dict | None, b: dict | None) -> bool:
    return bool(a and b and a.get("scheme") == b.get("scheme") == SCHEME
                and a.get("python_magic") == b.get("python_magic") and a.get("digest") == b.get("digest"))


__all__ = ["SCHEME", "same", "scorer_identity"]
