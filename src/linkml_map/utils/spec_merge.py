"""Utilities for loading and merging multiple transformation specification files.

Supports loading specs from multiple files or directories, handling both
standard ``TransformationSpecification`` dicts and the compact list-of-blocks
format used by per-variable sub-specs::

    # Standard format
    class_derivations:
      EntityName:
        populated_from: ...

    # List-of-blocks format (each item is a partial spec)
    - class_derivations:
        EntityName:
          populated_from: ...
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import yaml

from linkml_map.utils.mapping_set import anchor_mapping_set_paths

logger = logging.getLogger(__name__)


class SpecMergeError(ValueError):
    """Raised for expected, user-facing spec load/merge failures.

    Distinguishes conditions we deliberately raise with a precise message
    (no spec files found, conflicting derivations) from unexpected errors
    that should still surface as a traceback. CLI callers catch this to
    report the message cleanly instead of dumping a stack trace; subclassing
    :class:`ValueError` keeps backward compatibility for existing handlers.
    """


#: Spec-level fields whose value changes what is emitted, so fragments must agree on them
#: rather than letting file order pick one.
_MUST_AGREE_KEYS = frozenset({"mint_ids"})


def resolve_spec_paths(paths: tuple[str | Path, ...]) -> list[Path]:
    """Resolve a mix of file paths and directories to a flat list of YAML files.

    Directories are recursively searched for ``*.yaml`` and ``*.yml`` files.
    Files are included directly.

    :param paths: File paths or directory paths.
    :returns: Resolved YAML file paths in input order, with files discovered
        within each directory sorted before being appended.
    :raises FileNotFoundError: If a path does not exist.
    """
    resolved: list[Path] = []
    for p in paths:
        path = Path(p)
        if not path.exists():
            msg = f"Spec path does not exist: {path}"
            raise FileNotFoundError(msg)
        if path.is_dir():
            resolved.extend(sorted([*path.rglob("*.yaml"), *path.rglob("*.yml")]))
        else:
            resolved.append(path)
    return resolved


def load_spec_file(path: Path) -> list[dict[str, Any]]:
    """Load a YAML spec file and return a list of spec dicts.

    Handles two formats:

    1. A single dict (standard ``TransformationSpecification``).
    2. A YAML list of partial spec dicts (compact sub-spec format).

    :param path: Path to the YAML file.
    :returns: A list of one or more spec dicts.
    """
    with open(path) as f:
        data = yaml.safe_load(f)

    if isinstance(data, dict):
        specs = [data]
    elif isinstance(data, list):
        specs = [item for item in data if isinstance(item, dict)]
    else:
        logger.warning("Skipping %s: expected dict or list, got %s", path, type(data).__name__)
        return []
    for spec in specs:
        anchor_mapping_set_paths(spec, Path(path).parent)
    return specs


def merge_spec_dicts(spec_dicts: list[dict[str, Any]]) -> dict[str, Any]:
    """Merge multiple spec dicts into a single TransformationSpecification dict.

    Merge strategy:

    - ``class_derivations``: appended in order (list or dict values are
      accumulated into a single list).
    - ``class_defaults``, ``enum_derivations`` and ``mapping_sets``: merged by name (dict union).
      Raises on duplicate names with conflicting definitions.
    - ``slot_derivations``: merged by name (dict union). Raises on duplicate
      slot names with conflicting definitions.
    - Scalar fields (``title``, ``source_schema``, etc.): first non-None value
      wins, so file order decides between differing values.  Fields in
      ``_MUST_AGREE_KEYS`` change the output, so differing values raise instead.

    :param spec_dicts: A list of raw spec dicts to merge.
    :returns: A single merged spec dict.
    :raises SpecMergeError: If enum or slot derivations conflict on the same name, or
        fragments disagree on a field in ``_MUST_AGREE_KEYS``.
    """
    if not spec_dicts:
        return {}
    if len(spec_dicts) == 1:
        return spec_dicts[0]

    merged: dict[str, Any] = {}
    merged_class_derivations: list = []
    merged_enum_derivations: dict[str, Any] = {}
    merged_class_defaults: dict[str, Any] = {}
    merged_slot_derivations: dict[str, Any] = {}
    merged_mapping_sets: dict[str, Any] = {}

    _COLLECTION_KEYS = {"class_derivations", "class_defaults", "enum_derivations", "slot_derivations", "mapping_sets"}

    for spec in spec_dicts:
        # Accumulate class_derivations
        cd = spec.get("class_derivations")
        if cd is not None:
            if isinstance(cd, list):
                merged_class_derivations.extend(cd)
            elif isinstance(cd, dict):
                for name, body in cd.items():
                    merged_class_derivations.append({name: body} if body is not None else {name: {}})

        # Union class_defaults by name
        defaults = spec.get("class_defaults")
        if isinstance(defaults, dict):
            for name, body in defaults.items():
                if name in merged_class_defaults and merged_class_defaults[name] != body:
                    msg = f"Conflicting class_defaults for '{name}'"
                    raise SpecMergeError(msg)
                merged_class_defaults[name] = body

        # Union enum_derivations by name
        ed = spec.get("enum_derivations")
        if isinstance(ed, dict):
            for name, body in ed.items():
                if name in merged_enum_derivations and merged_enum_derivations[name] != body:
                    msg = f"Conflicting enum_derivations for '{name}'"
                    raise SpecMergeError(msg)
                merged_enum_derivations[name] = body

        # Union mapping_sets by name
        ms = spec.get("mapping_sets")
        if isinstance(ms, dict):
            for name, body in ms.items():
                if name in merged_mapping_sets and merged_mapping_sets[name] != body:
                    msg = f"Conflicting mapping_sets for '{name}'"
                    raise SpecMergeError(msg)
                merged_mapping_sets[name] = body

        # Union slot_derivations by name
        sd = spec.get("slot_derivations")
        if isinstance(sd, dict):
            for name, body in sd.items():
                if name in merged_slot_derivations and merged_slot_derivations[name] != body:
                    msg = f"Conflicting slot_derivations for '{name}'"
                    raise SpecMergeError(msg)
                merged_slot_derivations[name] = body

        # Scalar fields: first non-None wins, except where a disagreement changes the output
        for key, value in spec.items():
            if key in _MUST_AGREE_KEYS and key in merged and value is not None and merged[key] != value:
                msg = f"Conflicting values for '{key}' across spec files: {merged[key]!r} and {value!r}"
                raise SpecMergeError(msg)
            if key not in _COLLECTION_KEYS and key not in merged and value is not None:
                merged[key] = value

    if merged_class_derivations:
        merged["class_derivations"] = merged_class_derivations
    if merged_class_defaults:
        merged["class_defaults"] = merged_class_defaults
    if merged_enum_derivations:
        merged["enum_derivations"] = merged_enum_derivations
    if merged_slot_derivations:
        merged["slot_derivations"] = merged_slot_derivations
    if merged_mapping_sets:
        merged["mapping_sets"] = merged_mapping_sets

    return merged


def load_and_merge_specs(paths: tuple[str | Path, ...]) -> dict[str, Any]:
    """Load spec files from paths/directories and merge into a single spec dict.

    :param paths: File paths or directory paths to load.
    :returns: A single merged spec dict.
    :raises FileNotFoundError: If a path does not exist.
    :raises SpecMergeError: If no YAML files are found or derivations conflict.
    """
    file_paths = resolve_spec_paths(paths)
    if not file_paths:
        msg = "No YAML files found in the provided paths"
        raise SpecMergeError(msg)

    all_dicts: list[dict[str, Any]] = []
    for fp in file_paths:
        all_dicts.extend(load_spec_file(fp))

    if not all_dicts:
        msg = "No valid spec dicts found in the provided files"
        raise SpecMergeError(msg)

    return merge_spec_dicts(all_dicts)


def class_derivation_names(spec: dict[str, Any]) -> list[str]:
    """Extract the class_derivation names from a (merged) spec dict.

    Handles the three shapes ``class_derivations`` can take: a dict keyed by
    name, a list of expanded dicts (``{"name": "X", ...}``), or a list of
    compact single-key dicts (``{"X": {...}}``). Names are returned in
    encounter order without deduplication; callers that want a sorted, unique
    view (e.g. for display) apply ``sorted(set(...))`` themselves.

    :param spec: A spec dict, typically the output of :func:`load_and_merge_specs`.
    :returns: The class_derivation names in encounter order.

    >>> class_derivation_names({"class_derivations": {"Person": {}, "Org": {}}})
    ['Person', 'Org']
    >>> class_derivation_names({"class_derivations": [{"name": "Person"}, {"name": "Org"}]})
    ['Person', 'Org']
    >>> class_derivation_names({"class_derivations": [{"Person": {}}, {"Org": {}}]})
    ['Person', 'Org']
    >>> class_derivation_names({})
    []
    """
    cd = spec.get("class_derivations")
    names: list[str] = []
    if isinstance(cd, list):
        for item in cd:
            if not isinstance(item, dict):
                continue
            if "name" in item:  # expanded format
                names.append(item["name"])
            elif len(item) == 1:  # compact-key format
                names.append(next(iter(item)))
    elif isinstance(cd, dict):
        names.extend(cd.keys())
    return names
