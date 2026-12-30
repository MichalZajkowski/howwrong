"""Work with whatever a scientific function returns: numbers, arrays, tables and containers of them."""
from __future__ import annotations

import copy
import dataclasses
import math
import sys

MAX_VALUES = 32
TIMES_WORKS = {"uncertainties", "astropy", "pint", "torch", "jax", "jaxlib", "cupy", "dask", "sparse", "scipy", "mpmath"}


def _package(value) -> str:
    return type(value).__module__.split(".")[0]


def scaled(value, factor: float, _depth: int = 0):
    """The same result, but wrong by a known amount. Integers, text and flags are left alone."""
    kind = type(value)
    if kind is float or kind is complex:
        return value * factor
    if value is None or kind in (int, bool, str, bytes) or _depth > 4:
        return value
    np = sys.modules.get("numpy")
    if np is not None:
        if isinstance(value, np.ndarray):
            if value.dtype.kind in "fc":
                out = value * factor
                return out.astype(value.dtype) if getattr(out, "dtype", value.dtype) != value.dtype else out
            if value.dtype.kind == "O":
                out = value.copy()
                for index, item in np.ndenumerate(value):
                    out[index] = scaled(item, factor, _depth + 1)
                return out
            return value
        if isinstance(value, (np.floating, np.complexfloating)):
            return kind(value * factor)
    package = _package(value)
    if package == "pandas":
        return _scaled_pandas(value, factor)
    if package == "xarray":
        return _scaled_xarray(value, factor)
    if isinstance(value, tuple) and hasattr(value, "_fields"):
        out = tuple.__new__(kind, [scaled(v, factor, _depth + 1) for v in value])  # results of scipy.stats refuse a plain call
        for name, item in getattr(value, "__dict__", {}).items():
            out.__dict__[name] = scaled(item, factor, _depth + 1)
        return out
    if kind in (list, tuple):
        return kind(scaled(v, factor, _depth + 1) for v in value)
    if isinstance(value, dict):
        try:
            out = value.copy()
            for key, item in value.items():
                out[key] = scaled(item, factor, _depth + 1)
            return out
        except Exception:
            return value
    if package in TIMES_WORKS:
        try:
            return value * factor
        except Exception:
            pass
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        try:
            out = copy.copy(value)
            for part in dataclasses.fields(value):
                object.__setattr__(out, part.name, scaled(getattr(value, part.name), factor, _depth + 1))
            return out
        except Exception:
            return value
    return value


def _scaled_pandas(value, factor):
    kind = type(value).__name__
    if kind == "DataFrame":
        out = value.copy()
        for position in range(value.shape[1]):
            column = value.iloc[:, position]
            changed = _scaled_pandas(column, factor)
            if changed is not column:
                out.isetitem(position, changed)
        return out
    if kind in ("Series", "Index"):
        if getattr(value.dtype, "kind", "O") in "fc":
            return value * factor
        if value.dtype == object:  # text and numbers in one column, for example the result of a statistical test
            return value.map(lambda item: scaled(item, factor, 1)).astype(object)
    return value


def _scaled_xarray(value, factor):
    if hasattr(value, "data_vars"):
        return value.map(lambda v: _scaled_xarray(v, factor), keep_attrs=True)
    if hasattr(value, "copy") and getattr(value.dtype, "kind", "O") in "fc":
        return value.copy(data=value.data * factor)
    return value


def sample(value) -> dict:
    """A short summary of a result: up to 32 numbers, a total and a text part. ``f`` marks real numbers."""
    numbers: list[float] = []
    text: list[str] = []
    totals: list[float] = []
    is_float = [False]

    def add(item, depth: int = 0) -> None:
        if len(numbers) >= MAX_VALUES or depth > 4:
            return
        kind = type(item)
        if kind is float:
            is_float[0] = True
            numbers.append(item)
            return
        if kind in (int, bool):
            try:
                numbers.append(float(item))
            except OverflowError:
                text.append(str(item)[:40])
            return
        if item is None or kind in (str, bytes):
            text.append(repr(item)[:80])
            return
        if kind is complex:
            is_float[0] = True
            numbers.extend((item.real, item.imag))
            return
        np = sys.modules.get("numpy")
        package = _package(item)
        if package in ("pandas", "xarray"):
            if hasattr(item, "data_vars"):
                for name in item.data_vars:
                    add(item[name], depth + 1)
                return
            text.append(f"{kind.__name__}{getattr(item, 'shape', '')}")
            if hasattr(item, "dtypes") and hasattr(item, "columns"):
                for position in range(item.shape[1]):
                    add(np.asarray(item.iloc[:, position]), depth + 1)
                return
            try:
                item = np.asarray(item)
            except Exception:
                return
        if np is not None and isinstance(item, np.ndarray):
            _add_array(np, item, depth)
            return
        if np is not None and isinstance(item, np.generic):
            if isinstance(item, (np.floating, np.complexfloating)):
                is_float[0] = True
            try:
                numbers.append(float(item.real))
                if item.imag:
                    numbers.append(float(item.imag))
            except (TypeError, ValueError):
                text.append(repr(item)[:80])
            return
        if isinstance(item, dict):
            text.append(f"dict{len(item)}")
            for part in item.values():
                add(part, depth + 1)
            return
        if isinstance(item, (list, tuple)):
            text.append(f"{kind.__name__}{len(item)}")
            for part in item[:MAX_VALUES]:
                add(part, depth + 1)
            return
        nominal = getattr(item, "nominal_value", None)
        if isinstance(nominal, float):
            is_float[0] = True
            numbers.extend((nominal, float(item.std_dev)))
            return
        text.append(kind.__name__)
        if dataclasses.is_dataclass(item) and not isinstance(item, type):
            for part in dataclasses.fields(item):
                add(getattr(item, part.name, None), depth + 1)
            return
        if package in TIMES_WORKS and np is not None:
            try:
                _add_array(np, np.asarray(item, dtype=float), depth)
            except Exception:
                pass

    def _add_array(np, item, depth: int) -> None:
        text.append(f"array{item.shape}")
        if item.size == 0:
            return
        if item.dtype.kind in "fciub":
            if item.dtype.kind in "fc":
                is_float[0] = True
            step = max(1, item.size // MAX_VALUES)
            picked = np.asarray(item.flat[slice(0, None, step)])[:MAX_VALUES]
            numbers.extend(float(v) for v in picked.real)
            if item.dtype.kind == "c":
                numbers.extend(float(v) for v in picked.imag)
            if item.size > MAX_VALUES:
                with np.errstate(all="ignore"):
                    totals.append(float(np.nansum(np.abs(np.asarray(item)))))
        elif item.dtype.kind == "O":
            for part in list(item.flat[:MAX_VALUES]):
                add(part, depth + 1)
        else:
            text.append(repr(item.flat[0])[:40])

    try:
        add(value)
    except Exception as error:  # a result we cannot read must never break the project's test
        text.append(f"unreadable:{type(error).__name__}")
    return {"n": numbers, "s": "|".join(text)[:400], "t": totals, "f": is_float[0]}


def is_numerical(summary: dict) -> bool:
    return summary["f"] and any(v and math.isfinite(v) for v in summary["n"])


def difference(old: dict, new: dict) -> float | None:
    """Largest change relative to the largest original value. 0.0 means the same, None means changed but not measurable."""
    if len(old["n"]) != len(new["n"]) or old["s"] != new["s"]:
        return None
    largest = gap = 0.0
    broken = False
    for a, b in zip(old["n"], new["n"]):
        if a == b or (math.isnan(a) and math.isnan(b)):
            if math.isfinite(a):
                largest = max(largest, abs(a))
            continue
        if not (math.isfinite(a) and math.isfinite(b)):
            broken = True
            continue
        largest = max(largest, abs(a))
        gap = max(gap, abs(a - b))
    if broken:
        return None
    if gap == 0:
        same_total = all(a == b or (math.isnan(a) and math.isnan(b)) or abs(a - b) <= 1e-12 * abs(a) for a, b in zip(old["t"], new["t"]))
        return 0.0 if same_total else None
    return gap / largest if largest else None
