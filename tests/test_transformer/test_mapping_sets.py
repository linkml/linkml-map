"""A slot derivation's ``mapped_by`` maps values through SSSOM mapping sets."""

import logging

import pytest
import yaml
from click.testing import CliRunner
from linkml_runtime import SchemaView

from linkml_map import ObjectTransformer
from linkml_map.cli.cli import main
from linkml_map.inference.inverter import TransformationSpecificationInverter
from linkml_map.transformer.errors import TransformationError
from linkml_map.utils.mapping_set import MappingSetError, load_mapping_table, read_sssom_tsv
from linkml_map.validator import validate_spec_file

SOURCE = """\
id: https://example.org/s
name: s
prefixes:
  linkml: https://w3id.org/linkml/
imports:
  - linkml:types
default_range: string
classes:
  deaths:
    attributes:
      pid:
        identifier: true
      code:
      codes:
        multivalued: true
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
  Death:
    attributes:
      pid:
        identifier: true
      cause:
      causes:
        multivalued: true
"""

HEADER = """\
#curie_map:
#  ICD9: http://example.org/icd9/
#  ICD10: http://example.org/icd10/
#  GROUP: http://example.org/group/
#mapping_set_id: https://example.org/test.sssom.tsv
"""

ICD = (
    HEADER
    + "subject_id\tsubject_label\tpredicate_id\tobject_id\tmapping_justification\tpredicate_modifier\n"
    + "ICD9:410\tinfarction\tskos:exactMatch\tICD10:I21\tsemapv:ManualMappingCuration\t\n"
    + "ICD9:401\thypertension\tskos:exactMatch\tICD10:I10\tsemapv:ManualMappingCuration\t\n"
    + "ICD9:401\thypertension\tskos:broadMatch\tICD10:I15\tsemapv:ManualMappingCuration\t\n"
    + "ICD9:250\tdiabetes\tskos:broadMatch\tICD10:E10\tsemapv:ManualMappingCuration\t\n"
    + "ICD9:250\tdiabetes\tskos:broadMatch\tICD10:E11\tsemapv:ManualMappingCuration\t\n"
    + "ICD9:414\tischaemia\tskos:narrowMatch\tICD10:I25\tsemapv:ManualMappingCuration\t\n"
    + "ICD9:799\tunknown\tskos:exactMatch\tsssom:NoTermFound\tsemapv:ManualMappingCuration\t\n"
    + 'ICD9:V70\t"check ""up"""\tskos:exactMatch\tICD10:Z00\tsemapv:ManualMappingCuration\tNot\n'
)

GROUPS = (
    HEADER
    + "subject_id\tpredicate_id\tobject_id\tmapping_justification\n"
    + "ICD10:I21\tskos:exactMatch\tGROUP:heart\tsemapv:ManualMappingCuration\n"
    + "ICD10:I10\tskos:exactMatch\tGROUP:heart\tsemapv:ManualMappingCuration\n"
)


@pytest.fixture
def spec_dir(tmp_path):
    (tmp_path / "mappings").mkdir()
    (tmp_path / "mappings" / "icd.sssom.tsv").write_text(ICD)
    (tmp_path / "mappings" / "groups.sssom.tsv").write_text(GROUPS)
    (tmp_path / "source.yaml").write_text(SOURCE)
    (tmp_path / "target.yaml").write_text(TARGET)
    return tmp_path


def _spec(spec_dir, slot: dict, name: str = "cause", icd: dict | None = None) -> dict:
    return {
        "mapping_sets": {
            "icd": {"path": str(spec_dir / "mappings" / "icd.sssom.tsv"), **(icd or {})},
            "groups": {"path": str(spec_dir / "mappings" / "groups.sssom.tsv")},
        },
        "class_derivations": {
            "Death": {
                "populated_from": "deaths",
                "slot_derivations": {"pid": {"populated_from": "pid"}, name: {"populated_from": "code", **slot}},
            }
        },
    }


def _transformer(spec: dict) -> ObjectTransformer:
    return ObjectTransformer(
        specification=spec, source_schemaview=SchemaView(SOURCE), target_schemaview=SchemaView(TARGET)
    )


def _map(tr: ObjectTransformer, code, slot: str = "cause"):
    return tr.map_object({"pid": "P1", "code": code}, source_type="deaths").get(slot)


@pytest.mark.parametrize(
    ("code", "expected"),
    [
        ("ICD9:410", "ICD10:I21"),
        ("ICD9:401", "ICD10:I10"),
        ("ICD9:250", None),
        ("ICD9:799", None),
        ("ICD9:V70", None),
        ("ICD9:000", None),
        (None, None),
    ],
)
def test_value_is_mapped_by_exact_match(spec_dir, code, expected):
    """Only skos:exactMatch counts by default; a negated or no-term-found mapping is not a mapping."""
    assert _map(_transformer(_spec(spec_dir, {"mapped_by": "icd"})), code) == expected


def test_unmapped_and_missing_values_take_the_fills(spec_dir):
    """A mapping set leaves a value unmapped just as value_mappings does."""
    fills = {"mapped_by": "icd", "value_if_unmapped": "ICD10:R99", "value_if_missing": "ICD10:R98"}
    tr = _transformer(_spec(spec_dir, fills))
    assert _map(tr, "ICD9:799") == "ICD10:R99"
    assert _map(tr, None) == "ICD10:R98"


def test_value_mappings_take_precedence(spec_dir):
    """A slot's own mapping overrides the set for the values it lists."""
    tr = _transformer(_spec(spec_dir, {"mapped_by": "icd", "value_mappings": {"ICD9:410": "ICD10:I22"}}))
    assert _map(tr, "ICD9:410") == "ICD10:I22"
    assert _map(tr, "ICD9:401") == "ICD10:I10"


def test_preferred_predicate_wins(spec_dir):
    """With several accepted predicates, a value's mappings under the first it has are the ones used."""
    broad_too = {"predicates": ["skos:exactMatch", "skos:broadMatch"]}
    tr = _transformer(_spec(spec_dir, {"mapped_by": "icd"}, icd=broad_too))
    assert _map(tr, "ICD9:401") == "ICD10:I10"
    broad_first = {"predicates": ["skos:broadMatch", "skos:exactMatch"]}
    tr = _transformer(_spec(spec_dir, {"mapped_by": "icd"}, icd=broad_first))
    assert _map(tr, "ICD9:401") == "ICD10:I15"
    assert _map(tr, "ICD9:410") == "ICD10:I21"


def test_several_targets_fill_a_multivalued_slot_and_fail_a_single_valued_one(spec_dir):
    """A one-to-many mapping is every target for a multivalued slot, and an error for a single-valued one."""
    icd = {"predicates": ["skos:broadMatch"]}
    tr = _transformer(_spec(spec_dir, {"mapped_by": "icd"}, name="causes", icd=icd))
    assert _map(tr, "ICD9:250", "causes") == ["ICD10:E10", "ICD10:E11"]
    assert _map(tr, "ICD9:401", "causes") == ["ICD10:I15"]
    tr = _transformer(_spec(spec_dir, {"mapped_by": "icd"}, icd=icd))
    with pytest.raises(TransformationError, match="multiple values"):
        _map(tr, "ICD9:250")


def test_each_value_of_a_list_is_mapped(spec_dir):
    """A multivalued source slot maps element by element, dropping the unmapped ones."""
    spec = _spec(spec_dir, {"mapped_by": "icd"}, name="causes")
    spec["class_derivations"]["Death"]["slot_derivations"]["causes"]["populated_from"] = "codes"
    tr = _transformer(spec)
    row = {"pid": "P1", "codes": ["ICD9:410", "ICD9:000", "ICD9:401"]}
    assert tr.map_object(row, source_type="deaths")["causes"] == ["ICD10:I21", "ICD10:I10"]
    assert tr.map_object({"pid": "P1", "codes": ["ICD9:000"]}, source_type="deaths")["causes"] is None


def test_prefixes_bridge_bare_codes(spec_dir):
    """source_prefix is added before the lookup and target_prefix removed after it."""
    icd = {"source_prefix": "ICD9", "target_prefix": "ICD10"}
    tr = _transformer(_spec(spec_dir, {"mapped_by": "icd"}, icd=icd))
    assert _map(tr, "410") == "I21"
    assert _map(tr, 410) == "I21"
    assert _map(tr, "ICD9:410") is None


@pytest.mark.parametrize(
    ("predicates", "code", "expected"),
    [
        (None, "ICD10:I21", "ICD9:410"),
        (None, "ICD10:I25", None),
        (["skos:broadMatch"], "ICD10:I25", "ICD9:414"),
        (["skos:narrowMatch"], "ICD10:I15", "ICD9:401"),
        (["skos:narrowMatch"], "ICD10:I25", None),
    ],
)
def test_inverted_set_maps_object_to_subject(spec_dir, predicates, code, expected):
    """Inverted, a file's narrowMatch is used as a broadMatch and the other way round."""
    icd = {"invert": True, **({"predicates": predicates} if predicates else {})}
    assert _map(_transformer(_spec(spec_dir, {"mapped_by": "icd"}, icd=icd)), code) == expected


def test_inverting_a_predicate_with_no_inverse_is_an_error(spec_dir):
    """An inverted set can't accept a predicate whose inverse isn't known."""
    icd = {"invert": True, "predicates": ["oboInOwl:hasDbXref"]}
    with pytest.raises(MappingSetError, match="oboInOwl:hasDbXref has no known inverse"):
        _transformer(_spec(spec_dir, {"mapped_by": "icd"}, icd=icd))


@pytest.mark.parametrize(
    ("code", "expected"),
    [("ICD9:410", "GROUP:heart"), ("ICD9:401", "GROUP:heart"), ("ICD9:414", None), ("ICD10:I21", None)],
)
def test_sets_are_chained_in_order(spec_dir, code, expected):
    """Each set maps the result of the one before; a miss at any step leaves the value unmapped."""
    assert _map(_transformer(_spec(spec_dir, {"mapped_by": ["icd", "groups"]})), code) == expected


def test_chained_results_are_deduplicated(spec_dir):
    """Two values that reach the same target through a chain yield it once."""
    spec = _spec(spec_dir, {"mapped_by": ["icd", "groups"]}, name="causes")
    spec["class_derivations"]["Death"]["slot_derivations"]["causes"]["populated_from"] = "codes"
    row = {"pid": "P1", "codes": ["ICD9:410", "ICD9:401"]}
    assert _transformer(spec).map_object(row, source_type="deaths")["causes"] == ["GROUP:heart"]


def test_unknown_mapping_set_is_an_error(spec_dir):
    """A mapped_by name with no declaration fails the row that uses it."""
    with pytest.raises(TransformationError, match="nope, which is not in mapping_sets"):
        _map(_transformer(_spec(spec_dir, {"mapped_by": "nope"})), "ICD9:410")


def _write_spec(spec_dir, slot: dict, **kwargs) -> None:
    spec = _spec(spec_dir, slot, **kwargs)
    spec["mapping_sets"]["icd"]["path"] = "mappings/icd.sssom.tsv"
    spec["mapping_sets"]["groups"]["path"] = "mappings/groups.sssom.tsv"
    (spec_dir / "spec.yaml").write_text(yaml.dump(spec, sort_keys=False))


@pytest.mark.parametrize("load", ["file", "directory"])
def test_relative_path_is_resolved_against_the_spec_file(spec_dir, load):
    """A mapping set's path is relative to the spec that declares it, not the working directory."""
    _write_spec(spec_dir, {"mapped_by": "icd"})
    tr = ObjectTransformer(source_schemaview=SchemaView(SOURCE), target_schemaview=SchemaView(TARGET))
    if load == "file":
        tr.load_transformer_specification(spec_dir / "spec.yaml")
    else:
        (spec_dir / "specs").mkdir()
        (spec_dir / "spec.yaml").rename(spec_dir / "specs" / "spec.yaml")
        (spec_dir / "mappings").rename(spec_dir / "specs" / "mappings")
        tr.load_transformer_specifications((spec_dir / "specs",))
    assert _map(tr, "ICD9:410") == "ICD10:I21"


@pytest.mark.parametrize(
    ("content", "error"),
    [
        (None, "Mapping set file not found"),
        ("subject_id\tobject_id\nICD9:410\tICD10:I21\n", "no predicate_id column"),
        ("subject_id\tpredicate_id\tobject_id\nICD9:410\tskos:exactMatch\tICD10:I21\n", "'ICD9:410' has no prefix"),
        (HEADER + "subject_id\tpredicate_id\tobject_id\n410\tskos:exactMatch\tICD10:I21\n", "'410' has no prefix"),
    ],
)
def test_unreadable_file_is_an_error(tmp_path, content, error):
    """A missing file, a missing column, or an undeclared prefix stops the load."""
    path = tmp_path / "bad.sssom.tsv"
    if content is not None:
        path.write_text(content)
    with pytest.raises(MappingSetError, match=error):
        load_mapping_table("bad", path)


def test_metadata_block_may_be_indented_after_the_hash(tmp_path):
    """The spec allows the same number of spaces after each ``#``."""
    path = tmp_path / "spaced.sssom.tsv"
    path.write_text(ICD.replace("#", "# "))
    assert ("ICD9:410", "skos:exactMatch", "ICD10:I21") in read_sssom_tsv(path)


def test_map_data_reports_unmapped_values(spec_dir, caplog):
    """The run ends with how many values a mapping set left unmapped, and which."""
    _write_spec(spec_dir, {"mapped_by": "icd"})
    (spec_dir / "data").mkdir()
    (spec_dir / "data" / "deaths.tsv").write_text(
        "pid\tcode\nP1\tICD9:410\nP2\tICD9:000\nP3\tICD9:000\nP4\tICD9:250\nP5\t\n"
    )
    with caplog.at_level(logging.WARNING):
        result = CliRunner().invoke(
            main,
            [
                "map-data",
                "-T",
                str(spec_dir / "spec.yaml"),
                "-s",
                str(spec_dir / "source.yaml"),
                "--target-schema",
                str(spec_dir / "target.yaml"),
                "-f",
                "json",
                str(spec_dir / "data"),
            ],
        )
    assert result.exit_code == 0, result.output
    assert "mapped_by icd: 3 of 4 values had no mapping (2 distinct), most often: ICD9:000 (2), ICD9:250 (1)" in (
        caplog.text
    )


def _validate(spec_dir, slot: dict, **kwargs) -> list[tuple[str, str, str]]:
    _write_spec(spec_dir, slot, **kwargs)
    messages = validate_spec_file(
        spec_dir / "spec.yaml", source_schema=spec_dir / "source.yaml", target_schema=spec_dir / "target.yaml"
    )
    return [(m.severity, m.path, m.message) for m in messages]


def test_validate_spec_accepts_a_usable_mapping_set(spec_dir):
    """A set that loads, used on a slot it can't overfill, raises nothing."""
    assert _validate(spec_dir, {"mapped_by": ["icd", "groups"]}) == []


@pytest.mark.parametrize(
    ("slot", "name", "icd", "severity", "path", "message"),
    [
        (
            {"mapped_by": "nope"},
            "cause",
            {},
            "error",
            "class_derivations[Death].slot_derivations[cause].mapped_by",
            "mapped_by names 'nope', which is not in mapping_sets",
        ),
        (
            {"mapped_by": "icd"},
            "cause",
            {"invert": True, "predicates": ["oboInOwl:hasDbXref"]},
            "error",
            "mapping_sets[icd]",
            "oboInOwl:hasDbXref has no known inverse",
        ),
        (
            {"mapped_by": "icd"},
            "cause",
            {"predicates": ["skos:broadMatch"]},
            "warning",
            "class_derivations[Death].slot_derivations[cause].mapped_by",
            "1 source value(s) map to more than one value, but the target slot is single-valued",
        ),
        (
            {"mapped_by": ["icd", "icd"]},
            "causes",
            {"predicates": ["skos:broadMatch", "skos:narrowMatch"]},
            "warning",
            "class_derivations[Death].slot_derivations[causes].mapped_by",
            "broadens a value and then narrows it",
        ),
    ],
)
def test_validate_spec_reports_mapping_set_problems(spec_dir, slot, name, icd, severity, path, message):
    """An unusable set or unknown name is an error; an ambiguous or broaden-then-narrow chain is a warning."""
    found = _validate(spec_dir, slot, name=name, icd=icd)
    assert [(s, p) for s, p, _ in found] == [(severity, path)]
    assert message in found[0][2]


def test_validate_spec_reports_a_missing_file(spec_dir):
    """A mapping set whose file isn't there is an error, found relative to the spec."""
    _write_spec(spec_dir, {"mapped_by": "icd"})
    (spec_dir / "mappings" / "icd.sssom.tsv").unlink()
    messages = validate_spec_file(spec_dir / "spec.yaml")
    assert [(m.severity, m.path) for m in messages] == [("error", "mapping_sets[icd]")]
    assert "Mapping set file not found" in messages[0].message


def test_inverted_spec_maps_back(spec_dir):
    """Inverting a spec reads each mapping set the other way and reverses the chain."""
    icd = {"source_prefix": "ICD9", "predicates": ["skos:exactMatch", "skos:narrowMatch"]}
    inverter = TransformationSpecificationInverter(
        source_schemaview=SchemaView(SOURCE), target_schemaview=SchemaView(TARGET)
    )

    chained = _transformer(_spec(spec_dir, {"mapped_by": ["icd", "groups"]}, icd=icd))
    inverted = inverter.invert(chained.specification)
    assert inverted.class_derivations[0].slot_derivations["code"].mapped_by == ["groups", "icd"]

    forward = _transformer(_spec(spec_dir, {"mapped_by": "icd"}, icd=icd))
    inverted = inverter.invert(forward.specification)
    icd_back = inverted.mapping_sets["icd"]
    assert (icd_back.invert, icd_back.source_prefix, icd_back.target_prefix) == (True, None, "ICD9")
    assert icd_back.predicates == ["skos:exactMatch", "skos:broadMatch"]

    backward = ObjectTransformer(
        source_schemaview=SchemaView(TARGET), target_schemaview=SchemaView(SOURCE), specification=inverted
    )
    for code, cause in [("410", "ICD10:I21"), ("414", "ICD10:I25")]:
        assert forward.map_object({"pid": "P1", "code": code}, source_type="deaths")["cause"] == cause
        assert backward.map_object({"pid": "P1", "cause": cause}, source_type="Death")["code"] == code
