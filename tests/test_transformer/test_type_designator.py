"""Tests for objects whose type designator names a subclass of the slot range.

See https://github.com/linkml/linkml-map/issues/412.
"""

import copy
from typing import Any

import pytest
import yaml
from linkml_runtime import SchemaView

from linkml_map.transformer.object_transformer import ObjectTransformer

SCHEMA = """
id: https://example.org/agents
name: agents
prefixes:
  linkml: https://w3id.org/linkml/
  ex: https://example.org/
  schema: http://schema.org/
default_prefix: ex
imports:
  - linkml:types
default_range: string
classes:
  Container:
    tree_root: true
    attributes:
      agents:
        range: Agent
        multivalued: true
        inlined_as_list: true
      owner:
        range: Agent
        inlined: true
  Agent:
    attributes:
      id:
        identifier: true
      type:
        designates_type: true
  Person:
    is_a: Agent
    class_uri: schema:Person
    attributes:
      orcid:
  Author:
    is_a: Person
  Unrelated:
    attributes:
      name:
"""

SPEC = """
class_derivations:
  Container:
    slot_derivations:
      agents:
      owner:
  Agent:
    slot_derivations:
      id:
      type:
  Person:
    slot_derivations:
      id:
      type:
      orcid:
"""

ORCID = "0000-0001-2345-6789"


def _transform(data: dict, *, index: bool, schema: str = SCHEMA, spec: str = SPEC) -> Any:
    """Map *data* from the schema to itself."""
    tr = ObjectTransformer(source_schemaview=SchemaView(schema), target_schemaview=SchemaView(schema))
    tr.create_transformer_specification(yaml.safe_load(spec))
    data = copy.deepcopy(data)
    if index:
        tr.index(data, "Container")
    return tr.map_object(data, source_type="Container")


@pytest.mark.parametrize("index", [True, False])
@pytest.mark.parametrize("type_name", ["Person", "Author"])
def test_object_is_mapped_as_the_class_it_names(index: bool, type_name: str) -> None:
    """The derivation of the named class is used, or of its closest ancestor that has one."""
    person = {"id": "ex:alice", "type": type_name, "orcid": ORCID}
    result = _transform({"agents": [person], "owner": person}, index=index)
    assert result == {"agents": [person], "owner": person}


@pytest.mark.parametrize("index", [True, False])
@pytest.mark.parametrize(
    "agent", [{"id": "ex:a", "type": "Agent"}, {"id": "ex:a"}, {"id": "ex:a", "type": "Unrelated"}]
)
def test_other_objects_are_mapped_as_the_slot_range(index: bool, agent: dict) -> None:
    """Without a designator that names a subclass, the slot range decides as before."""
    result = _transform({"agents": [agent]}, index=index)
    assert result["agents"] == [{"id": "ex:a", "type": agent.get("type")}]


@pytest.mark.parametrize("value", ["schema:Person", "http://schema.org/Person", "ex:Person"])
def test_designator_can_be_a_uri(value: str) -> None:
    """A designator with a uriorcurie range names the class by its URI."""
    schema = SCHEMA.replace("designates_type: true", "designates_type: true\n        range: uriorcurie")
    person = {"id": "ex:alice", "type": value, "orcid": ORCID}
    assert _transform({"agents": [person]}, index=True, schema=schema)["agents"] == [person]


def test_subclass_without_a_derivation_of_its_own_uses_the_slot_range() -> None:
    """A spec that only derives the slot range keeps working."""
    spec = SPEC[: SPEC.index("  Person:")]
    person = {"id": "ex:alice", "type": "Person", "orcid": ORCID}
    assert _transform({"agents": [person]}, index=True, spec=spec)["agents"] == [{"id": "ex:alice", "type": "Person"}]
