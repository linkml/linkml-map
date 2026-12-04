"""Mapping tables read from SSSOM/TSV files, used by a slot derivation's ``mapped_by``.

Experimental. Covers the core of `SSSOM <https://mapping-commons.github.io/sssom/>`_: a
file with an embedded metadata block and the ``subject_id``, ``predicate_id`` and
``object_id`` columns. A mapping negated by ``predicate_modifier`` or stating
``sssom:NoTermFound`` is not a mapping. Other columns are ignored.
"""

from __future__ import annotations

import csv
import textwrap
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

DEFAULT_PREDICATES: tuple[str, ...] = ("skos:exactMatch",)

NO_TERM_FOUND = "sssom:NoTermFound"

#: Prefixes an SSSOM file may use without declaring them in its ``curie_map``.
BUILTIN_PREFIXES = frozenset({"owl", "rdf", "rdfs", "semapv", "skos", "sssom", "xsd", "linkml"})

_SYMMETRIC_PREDICATES = (
    "skos:exactMatch",
    "skos:closeMatch",
    "skos:relatedMatch",
    "owl:equivalentClass",
    "owl:equivalentProperty",
    "owl:sameAs",
    "semapv:crossSpeciesExactMatch",
)

#: The predicate that holds from object to subject when the key holds from subject to object.
INVERSE_PREDICATES: dict[str, str] = {
    **{p: p for p in _SYMMETRIC_PREDICATES},
    "skos:broadMatch": "skos:narrowMatch",
    "skos:narrowMatch": "skos:broadMatch",
    "semapv:crossSpeciesBroadMatch": "semapv:crossSpeciesNarrowMatch",
    "semapv:crossSpeciesNarrowMatch": "semapv:crossSpeciesBroadMatch",
}

BROADENING_PREDICATES = frozenset({"skos:broadMatch", "semapv:crossSpeciesBroadMatch"})
NARROWING_PREDICATES = frozenset({"skos:narrowMatch", "semapv:crossSpeciesNarrowMatch"})


class MappingSetError(ValueError):
    """A mapping set that can't be read or used as declared."""


def read_sssom_tsv(path: str | Path) -> list[tuple[str, str, str]]:
    """Read the ``(subject_id, predicate_id, object_id)`` of each mapping in an SSSOM/TSV file.

    Negated mappings, and rows without both a subject and an object, are left out.

    :raises MappingSetError: If the file is missing, lacks a required column, or uses
        an identifier whose prefix its ``curie_map`` doesn't declare.
    """
    path = Path(path)
    if not path.is_file():
        msg = f"Mapping set file not found: {path}"
        raise MappingSetError(msg)
    with open(path, encoding="utf-8", newline="") as f:
        lines = f.read().splitlines()
    n_metadata = next((i for i, line in enumerate(lines) if not line.startswith("#")), len(lines))
    metadata = yaml.safe_load(textwrap.dedent("\n".join(line[1:] for line in lines[:n_metadata]))) or {}
    declared = BUILTIN_PREFIXES | set(metadata.get("curie_map") or {})

    reader = csv.DictReader(lines[n_metadata:], delimiter="\t")
    missing = {"subject_id", "predicate_id", "object_id"} - set(reader.fieldnames or [])
    if missing:
        msg = f"{path}: not an SSSOM/TSV file, it has no {', '.join(sorted(missing))} column"
        raise MappingSetError(msg)

    mappings = []
    for row in reader:
        subject, predicate, obj = row["subject_id"], row["predicate_id"], row["object_id"]
        if not subject or not obj or row.get("predicate_modifier") == "Not":
            continue
        for curie in (subject, predicate, obj):
            prefix, colon, _ = curie.partition(":")
            if not colon or prefix not in declared:
                msg = (
                    f"{path}: {curie!r} has no prefix declared in the file's curie_map "
                    "(a separate metadata file is not read)"
                )
                raise MappingSetError(msg)
        mappings.append((subject, predicate, obj))
    return mappings


@dataclass(frozen=True)
class MappingTable:
    """A mapping set as a lookup from a source value to its target values."""

    name: str
    targets: dict[str, tuple[str, ...]]
    """The target values of each source CURIE, under the most preferred predicate it has."""
    predicates: tuple[str, ...]
    source_prefix: str | None = None

    def key(self, value: Any) -> str:
        """The CURIE that *value* is looked up as."""
        return f"{self.source_prefix}:{value}" if self.source_prefix else str(value)


def load_mapping_table(
    name: str,
    path: str | Path,
    predicates: Sequence[str] | None = None,
    invert: bool | None = False,
    source_prefix: str | None = None,
    target_prefix: str | None = None,
) -> MappingTable:
    """Read a mapping set's file into a table, as its declaration says to use it.

    :param predicates: Accepted predicates in order of preference, in the direction of
        use. Defaults to ``skos:exactMatch``.
    :param invert: Map from object to subject, taking each predicate's inverse.
    :param source_prefix: Prefix added to a value before lookup.
    :param target_prefix: Prefix removed from a mapped value.
    :raises MappingSetError: If the file can't be read, or the set is inverted and
        accepts a predicate with no known inverse.
    """
    accepted = tuple(predicates or DEFAULT_PREDICATES)
    if invert:
        unknown = [p for p in accepted if p not in INVERSE_PREDICATES]
        if unknown:
            msg = f"Mapping set {name!r} is inverted, but {', '.join(unknown)} has no known inverse"
            raise MappingSetError(msg)

    strip = f"{target_prefix}:" if target_prefix else ""
    ranked: dict[str, tuple[int, list[str]]] = {}
    for subject, predicate, obj in read_sssom_tsv(path):
        source, target = (obj, subject) if invert else (subject, obj)
        used_as = INVERSE_PREDICATES.get(predicate) if invert else predicate
        if used_as not in accepted or NO_TERM_FOUND in (source, target):
            continue
        rank = accepted.index(used_as)
        target = target.removeprefix(strip)
        best_rank, targets = ranked.get(source, (rank, []))
        if rank < best_rank:
            ranked[source] = (rank, [target])
        elif rank == best_rank and target not in targets:
            ranked[source] = (rank, [*targets, target])
    return MappingTable(
        name=name,
        targets={source: tuple(targets) for source, (_, targets) in ranked.items()},
        predicates=accepted,
        source_prefix=source_prefix,
    )


def _follow(tables: Sequence[MappingTable], keys: Iterable[str]) -> list[str]:
    """Map *keys* of the first table through every table in turn."""
    values = list(keys)
    for i, table in enumerate(tables):
        mapped: list[str] = []
        for value in values:
            for target in table.targets.get(value if i == 0 else table.key(value), ()):
                if target not in mapped:
                    mapped.append(target)
        values = mapped
    return values


def map_through(tables: Sequence[MappingTable], value: Any) -> list[str]:
    """The target values of *value* after each table in turn; empty if any step has none."""
    return _follow(tables, [tables[0].key(value)])


def ambiguous_sources(tables: Sequence[MappingTable]) -> list[str]:
    """Source CURIEs that map to more than one target value through *tables*."""
    return [key for key in tables[0].targets if len(_follow(tables, [key])) > 1]


def anchor_mapping_set_paths(spec: dict[str, Any], base: Path) -> None:
    """Resolve each mapping set's relative ``path`` against *base*, in place.

    Called on a raw specification dict as it is read from a file, so that a path is
    relative to the file that declares it however the specification is later merged.
    """
    mapping_sets = spec.get("mapping_sets")
    declarations = mapping_sets.values() if isinstance(mapping_sets, dict) else mapping_sets or []
    for declaration in declarations:
        if isinstance(declaration, dict) and declaration.get("path"):
            declaration["path"] = str(base / declaration["path"])
