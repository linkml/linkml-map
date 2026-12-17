"""A hidden slot derivation is derived like a visible one; it is only left out of the output.

See https://github.com/linkml/linkml-map/issues/292.
"""

from decimal import Decimal

import pytest
import yaml
from linkml_runtime import SchemaView

from linkml_map import ObjectTransformer
from linkml_map.transformer.errors import TransformationError

SOURCE = """\
id: https://example.org/s
name: s
prefixes:
  linkml: https://w3id.org/linkml/
imports:
  - linkml:types
default_range: string
classes:
  Person:
    attributes:
      id:
        identifier: true
      weight_text:
      nicknames:
        multivalued: true
      events:
        range: Event
        multivalued: true
        inlined_as_list: true
  Event:
    attributes:
      event_name:
        identifier: true
      event_date:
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
  Agent:
    attributes:
      id:
        identifier: true
      driving_since:
      triple_weight:
        range: decimal
      first_nickname:
  Event:
    attributes:
      event_name:
        identifier: true
      event_date:
"""

PERSON = {
    "id": "P:1",
    "weight_text": "0.1",
    "nicknames": ["Al"],
    "events": [
        {"event_name": "BORN", "event_date": "1984-01-01"},
        {"event_name": "PASSED_DRIVING_TEST", "event_date": "2002-05-06"},
    ],
}

#: (hidden slot derivation, reader of it, value the reader should get)
CASES = {
    "dictionary_key": (
        {"_events_by_name": {"populated_from": "events", "dictionary_key": "event_name"}},
        {"driving_since": {"expr": "slot('_events_by_name')['PASSED_DRIVING_TEST']['event_date']"}},
        "2002-05-06",
    ),
    "range": (
        {"_weight": {"populated_from": "weight_text", "range": "decimal"}},
        {"triple_weight": {"expr": "slot('_weight') * 3"}},
        Decimal("0.3"),
    ),
    "cast_collection_as": (
        {"_nickname": {"populated_from": "nicknames", "cast_collection_as": "SingleValued"}},
        {"first_nickname": {"expr": "slot('_nickname')"}},
        "Al",
    ),
}


def _transform(
    derived: dict, readers: dict, hide: bool, target_schema: str | None, event_derivation: bool = True
) -> dict:
    derived = {name: {**sd, "hide": hide} for name, sd in derived.items()}
    class_derivations = {
        "Agent": {"populated_from": "Person", "slot_derivations": {"id": None, **derived, **readers}},
    }
    if event_derivation:
        class_derivations["Event"] = {
            "populated_from": "Event",
            "slot_derivations": {"event_name": None, "event_date": None},
        }
    spec = {"class_derivations": class_derivations}
    tr = ObjectTransformer(
        specification=yaml.safe_load(yaml.dump(spec)),
        source_schemaview=SchemaView(SOURCE),
        target_schemaview=SchemaView(target_schema) if target_schema else None,
    )
    return tr.map_object(PERSON, source_type="Person")


@pytest.mark.parametrize("case", CASES)
@pytest.mark.parametrize(
    ("hide", "target_schema"),
    [(True, TARGET), (True, None), (False, None)],
    ids=["hidden", "hidden-no-target-schema", "visible-no-target-schema"],
)
def test_hidden_slot_is_derived_like_a_visible_one(case: str, hide: bool, target_schema: str | None) -> None:
    """dictionary_key, range and cast_collection_as apply to a hidden slot as to a visible one.

    The intermediate slots are not in the target schema, so the visible case runs without one.
    """
    derived, readers, expected = CASES[case]
    result = _transform(derived, readers, hide, target_schema)
    (reader,) = readers
    assert result[reader] == expected
    if hide:
        assert result == {"id": "P:1", reader: expected}


@pytest.mark.parametrize("target_schema", [TARGET, None])
def test_hidden_slot_keeps_source_objects_without_class_derivation(target_schema: str | None) -> None:
    """With no class derivation for Event, a hidden slot keeps the source events for slot().

    A visible slot can't emit source objects, so the same derivation fails there.
    """
    derived, readers, expected = CASES["dictionary_key"]
    result = _transform(derived, readers, True, target_schema, event_derivation=False)
    assert result == {"id": "P:1", "driving_since": expected}
    # dictionary_key builds new dicts instead of changing the source objects.
    assert PERSON["events"][1] == {"event_name": "PASSED_DRIVING_TEST", "event_date": "2002-05-06"}
    with pytest.raises(TransformationError, match="Could not find class derivation for Event"):
        _transform(derived, readers, False, None, event_derivation=False)
