"""Reading and writing of settings groups, shared by the reader settings and the writer settings.

A settings group is a frozen dataclass whose fields are its keys. :func:`build_group` reads a
mapping into a group: it rejects an unknown key, coerces each given value with the coercer of
its field, and keeps the default of each absent key. :func:`group_to_dict` writes a group back
to plain values, so that :func:`build_group` reads the result into an equal group.
"""

from __future__ import annotations

from dataclasses import fields, is_dataclass
from typing import Any, Callable, Mapping, TypeVar

G = TypeVar("G")

Coercer = Callable[[Any, str], Any]
"""Function that reads the value of one key, given the dotted name of the key for errors."""


def deep_merge(base: Mapping[str, Any], override: Mapping[str, Any]) -> dict[str, Any]:
    """Merge an override into a base mapping, key by key, at every depth.

    Examples
    --------
    >>> deep_merge({"a": {"b": 1, "c": 2}}, {"a": {"c": 3}})
    {'a': {'b': 1, 'c': 3}}
    """
    merged: dict[str, Any] = dict(base)
    for key, value in override.items():
        if isinstance(value, Mapping) and isinstance(merged.get(key), Mapping):
            merged[key] = deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def ensure_mapping(value: Any, context: str) -> Mapping[str, Any]:
    """Return a settings section as a mapping, with ``None`` read as an empty section.

    Raises
    ------
    TypeError
        If the section is neither a mapping nor ``None``.
    """
    if value is None:
        return {}
    if not isinstance(value, Mapping):
        raise TypeError(f"{context} must be a mapping")
    return value


def ensure_known_keys(data: Mapping[str, Any], *, allowed: set[str], context: str) -> None:
    """Reject the keys of a section that the section does not admit.

    Raises
    ------
    ValueError
        If the section holds an unknown key; the message names the section and the keys.
    """
    unknown = sorted(str(key) for key in data if key not in allowed)
    if unknown:
        raise ValueError(f"Unknown {context} key(s): {', '.join(unknown)}")


def as_str(value: Any, context: str) -> str:
    """Read a string."""
    if not isinstance(value, (str, int, float)) or isinstance(value, bool):
        raise TypeError(f"{context} must be a string")
    return str(value)


def as_optional_str(value: Any, context: str) -> str | None:
    """Read a string, or ``None``."""
    return None if value is None else as_str(value, context)


def as_bool(value: Any, context: str) -> bool:
    """Read a boolean."""
    if not isinstance(value, bool):
        raise TypeError(f"{context} must be true or false")
    return value


def as_int(value: Any, context: str) -> int:
    """Read an integer."""
    if not isinstance(value, int) or isinstance(value, bool):
        raise TypeError(f"{context} must be an integer")
    return value


def as_str_tuple(value: Any, context: str) -> tuple[str, ...]:
    """Read a list of strings."""
    if value is None:
        return ()
    if not isinstance(value, (list, tuple)) or not all(isinstance(item, str) for item in value):
        raise TypeError(f"{context} must be a list of strings")
    return tuple(value)


def as_str_mapping(value: Any, context: str) -> dict[str, str]:
    """Read a mapping of strings to strings; an empty mapping stays empty."""
    mapping = ensure_mapping(value, context)
    return {str(key): as_str(item, f"{context}.{key}") for key, item in mapping.items()}


DEFAULT_COERCERS: dict[str, Coercer] = {
    "str": as_str,
    "str | None": as_optional_str,
    "bool": as_bool,
    "int": as_int,
    "tuple[str, ...]": as_str_tuple,
    "Mapping[str, str]": as_str_mapping,
}
"""Coercer of a field by its annotation, for the fields without a coercer of their own."""


def build_group(
    cls: type[G],
    data: Any,
    context: str,
    coercers: Mapping[str, Coercer] | None = None,
) -> G:
    """Read a mapping into a settings group, where an absent key keeps its default.

    Parameters
    ----------
    cls : type
        Frozen dataclass of the group.
    data : Any
        Mapping of the group, or ``None`` for an empty group.
    context : str
        Dotted name of the group, such as ``read.headings``, quoted in errors.
    coercers : Mapping[str, Coercer], optional
        Coercer of each field whose annotation has no default coercer.

    Returns
    -------
    G
        Group with the given values and the defaults of the absent keys.

    Raises
    ------
    ValueError
        If the mapping holds an unknown key.
    TypeError
        If a value has the wrong type.
    """
    mapping = ensure_mapping(data, context)
    group_fields = fields(cls)  # type: ignore[arg-type]
    ensure_known_keys(mapping, allowed={item.name for item in group_fields}, context=context)
    values: dict[str, Any] = {}
    for item in group_fields:
        if item.name not in mapping:
            continue
        coerce = (coercers or {}).get(item.name) or DEFAULT_COERCERS.get(str(item.type))
        if coerce is None:
            raise TypeError(f"no coercer for {context}.{item.name}")
        values[item.name] = coerce(mapping[item.name], f"{context}.{item.name}")
    return cls(**values)


def group_to_dict(group: Any) -> dict[str, Any]:
    """Write a settings group as plain values: mappings, lists, strings, numbers and booleans."""
    return {item.name: _plain(getattr(group, item.name)) for item in fields(group)}


def _plain(value: Any) -> Any:
    """Convert one value of a group to plain values."""
    if hasattr(value, "to_value"):
        return value.to_value()
    if is_dataclass(value) and not isinstance(value, type):
        return group_to_dict(value)
    if isinstance(value, Mapping):
        return {key: _plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(item) for item in value]
    return value
