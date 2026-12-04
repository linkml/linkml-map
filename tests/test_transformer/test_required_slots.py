"""A class derivation's ``required_slots`` drops an object when one of them comes out empty."""

import logging

import pytest
import yaml
from click.testing import CliRunner
from linkml_runtime import SchemaView

from linkml_map import ObjectTransformer
from linkml_map.cli.cli import main
from linkml_map.loaders.data_loaders import DataLoader
from linkml_map.transformer.engine import transform_spec
from linkml_map.validator import validate_spec_semantics

SOURCE = """\
id: https://example.org/s
name: s
prefixes:
  linkml: https://w3id.org/linkml/
imports:
  - linkml:types
default_range: string
classes:
  answers:
    attributes:
      pid:
        identifier: true
      status:
      sbp:
        range: integer
      dbp:
        range: integer
"""

TARGET = """\
id: https://example.org/t
name: t
prefixes:
  linkml: https://w3id.org/linkml/
imports:
  - linkml:types
default_range: string
classes:
  Condition:
    attributes:
      id:
        identifier: true
      status:
        range: StatusEnum
      kind:
  ObservationSet:
    attributes:
      id:
        identifier: true
      kind:
      observations:
        range: Observation
        multivalued: true
        inlined_as_list: true
  Observation:
    attributes:
      kind:
      value:
        range: integer
enums:
  StatusEnum:
    permissible_values:
      PRESENT:
      ABSENT:
      UNKNOWN:
"""

ROWS = "pid\tstatus\tsbp\tdbp\nP1\tY\t120\t80\nP2\tN\t\t85\nP3\tX\t\t\nP4\t\t\t\n"


@pytest.fixture
def data_dir(tmp_path):
    (tmp_path / "answers.tsv").write_text(ROWS)
    return tmp_path


def _transformer(class_derivations: dict) -> ObjectTransformer:
    spec = yaml.safe_load(yaml.dump({"class_derivations": class_derivations}, sort_keys=False))
    return ObjectTransformer(
        specification=spec, source_schemaview=SchemaView(SOURCE), target_schemaview=SchemaView(TARGET)
    )


def _stream(class_derivations: dict, data_dir) -> list[dict]:
    tr = _transformer(class_derivations)
    return list(transform_spec(tr, DataLoader(data_dir, schemaview=tr.source_schemaview)))


def _condition(status: dict | None = None, **extra) -> dict:
    return {
        "populated_from": "answers",
        **extra,
        "slot_derivations": {
            "id": {"populated_from": "pid"},
            "kind": {"value": "smoking"},
            "status": {
                "populated_from": "status",
                "value_mappings": {"Y": "PRESENT", "N": "ABSENT"},
                **(status or {}),
            },
        },
    }


def _ids(records: list[dict]) -> list[str]:
    return [r["id"] for r in records]


def test_record_without_a_required_slot_is_dropped(data_dir):
    """An unmapped or missing status drops the record, though its id and constant are filled."""
    assert _ids(_stream({"Condition": _condition()}, data_dir)) == ["P1", "P2", "P3", "P4"]
    assert _ids(_stream({"Condition": _condition(required_slots=["status"])}, data_dir)) == ["P1", "P2"]


@pytest.mark.parametrize(
    ("fill", "expected"),
    [
        ({"value_if_unmapped": "UNKNOWN"}, ["P1", "P2", "P3"]),
        ({"value_if_missing": "UNKNOWN"}, ["P1", "P2", "P4"]),
    ],
)
def test_a_filled_slot_counts_as_present(data_dir, fill, expected):
    """A fill gives the slot a value, so the record is kept."""
    assert _ids(_stream({"Condition": _condition(fill, required_slots=["status"])}, data_dir)) == expected


def test_every_required_slot_must_be_present():
    """One empty slot among several is enough to drop the record."""
    tr = _transformer({"Condition": _condition(required_slots=["kind", "status"])})
    assert tr.map_object({"pid": "P1", "status": "Y"}, source_type="answers")["status"] == "PRESENT"
    assert tr.map_object({"pid": "P3", "status": "X"}, source_type="answers") is None


def test_a_hidden_slot_can_be_required():
    """The check sees a hidden slot, which is derived but not written out."""
    spec = _condition(required_slots=["seen"])
    spec["slot_derivations"]["seen"] = {"populated_from": "sbp", "hide": True}
    tr = _transformer({"Condition": spec})
    assert tr.map_object({"pid": "P1", "status": "Y", "sbp": 120}, source_type="answers") == {
        "id": "P1",
        "kind": "smoking",
        "status": "PRESENT",
    }
    assert tr.map_object({"pid": "P2", "status": "N"}, source_type="answers") is None


def _observation(kind: str, column: str) -> dict:
    return {
        "Observation": {
            "required_slots": ["value"],
            "slot_derivations": {"kind": {"value": kind}, "value": {"populated_from": column}},
        }
    }


def _observation_set(**extra) -> dict:
    return {
        "populated_from": "answers",
        **extra,
        "slot_derivations": {
            "id": {"populated_from": "pid"},
            "kind": {"value": "blood pressure"},
            "observations": {"class_derivations": [_observation("systolic", "sbp"), _observation("diastolic", "dbp")]},
        },
    }


def test_nested_object_without_a_required_slot_is_dropped(data_dir):
    """A nested object kept non-empty by a constant is left out when its required slot is empty."""
    results = _stream({"ObservationSet": _observation_set()}, data_dir)
    kinds = [[o["kind"] for o in r["observations"]] for r in results]
    assert kinds == [["systolic", "diastolic"], ["diastolic"], [], []]


def test_dropped_children_cascade_to_the_parent(data_dir):
    """A parent requiring a slot that its dropped children leave empty is dropped in turn."""
    results = _stream({"ObservationSet": _observation_set(required_slots=["observations"])}, data_dir)
    assert _ids(results) == ["P1", "P2"]


@pytest.mark.parametrize(
    ("required_slots", "expected"),
    [
        (["status"], []),
        (["id", "status"], []),
        (["no_such_slot"], ["required_slots names 'no_such_slot'"]),
    ],
)
def test_validate_spec_checks_required_slot_names(required_slots, expected):
    """A misspelled name is caught before the run, not left to drop every record."""
    spec = {"class_derivations": {"Condition": _condition(required_slots=required_slots)}}
    messages = validate_spec_semantics(spec, source_schemaview=SchemaView(SOURCE), strict=True)
    errors = [m for m in messages if m.severity == "error"]
    assert [m.path for m in errors] == ["class_derivations[Condition].required_slots"] * len(expected)
    assert all(e in m.message for e, m in zip(expected, errors))


@pytest.mark.parametrize(
    ("mappings", "kept_none"),
    [({"Y": "PRESENT"}, False), ({"Q": "PRESENT"}, True)],
)
def test_map_data_warns_when_required_slots_keep_no_objects(data_dir, mappings, kept_none, caplog):
    """Dropping every record is worth a look; dropping some says nothing."""
    (data_dir / "source.yaml").write_text(SOURCE)
    spec = {"class_derivations": {"Condition": _condition({"value_mappings": mappings}, required_slots=["status"])}}
    (data_dir / "spec.yaml").write_text(yaml.dump(spec, sort_keys=False))
    with caplog.at_level(logging.WARNING):
        result = CliRunner().invoke(
            main,
            [
                "map-data",
                "--strict",
                "-T",
                str(data_dir / "spec.yaml"),
                "-s",
                str(data_dir / "source.yaml"),
                "-f",
                "json",
                str(data_dir),
            ],
        )
    assert result.exit_code == 0, result.output
    warning = "Condition from answers: required_slots ['status'] kept none of 4 objects"
    assert (warning in caplog.text) == kept_none


def test_validate_spec_accepts_an_inherited_required_slot():
    """A slot derived on an is_a ancestor can be required, as it can at run time."""
    base = {"slot_derivations": {"status": {"populated_from": "status", "value_mappings": {"Y": "PRESENT"}}}}
    child = {
        "populated_from": "answers",
        "is_a": "Base",
        "required_slots": ["status"],
        "slot_derivations": {"id": {"populated_from": "pid"}},
    }
    class_derivations = {"Base": base, "Condition": child}
    messages = validate_spec_semantics(
        {"class_derivations": class_derivations}, source_schemaview=SchemaView(SOURCE), strict=True
    )
    assert [m for m in messages if "required_slots" in m.path] == []
    tr = _transformer(class_derivations)
    assert tr.map_object({"pid": "P1", "status": "Y"}, source_type="answers") == {"id": "P1", "status": "PRESENT"}
    assert tr.map_object({"pid": "P3", "status": "X"}, source_type="answers") is None


def test_derivations_sharing_a_name_are_counted_apart():
    """One derivation keeping every object doesn't hide another of the same name keeping none."""
    tr = _transformer({"ObservationSet": _observation_set()})
    for pid, dbp in (("P1", 80), ("P2", 85)):
        tr.map_object({"pid": pid, "dbp": dbp}, source_type="answers")
    counts = {cd.slot_derivations["kind"].value: n for cd, n in tr.required_counts.values()}
    assert counts == {"systolic": [2, 0], "diastolic": [2, 2]}
