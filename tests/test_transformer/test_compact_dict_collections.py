"""Compact dict collections: SimpleDict scalars and dict output shape.

See https://github.com/linkml/linkml-map/issues/434.
"""

import copy

import pytest
import yaml
from linkml_runtime import SchemaView

from linkml_map.transformer.object_transformer import ObjectTransformer

SCHEMA = """
id: https://example.org/s
name: s
prefixes:
  linkml: https://w3id.org/linkml/
  ex: https://example.org/
default_prefix: ex
imports:
  - linkml:types
default_range: string
classes:
  SchemaDef:
    tree_root: true
    attributes:
      id:
      prefixes:
        range: Prefix
        multivalued: true
        inlined: true
      classes:
        range: ClassDef
        multivalued: true
        inlined: true
  Prefix:
    attributes:
      prefix_prefix:
        key: true
      prefix_reference:
        required: true
  ClassDef:
    attributes:
      name:
        key: true
      description:
"""

SPEC = """
class_derivations:
  SchemaDef:
    slot_derivations:
      id:
      prefixes:
      classes:
  Prefix:
    slot_derivations:
      prefix_prefix:
      prefix_reference:
  ClassDef:
    slot_derivations:
      name:
      description:
"""

DATA = {
    "id": "https://example.org/meta",
    "prefixes": {"ex": "https://example.org/", "linkml": "https://w3id.org/linkml/"},
    "classes": {"Book": {"description": "A book"}, "Loan": {"description": "A loan"}},
}

EXPECTED = {
    "id": "https://example.org/meta",
    "prefixes": {
        "ex": {"prefix_prefix": "ex", "prefix_reference": "https://example.org/"},
        "linkml": {"prefix_prefix": "linkml", "prefix_reference": "https://w3id.org/linkml/"},
    },
    "classes": {
        "Book": {"name": "Book", "description": "A book"},
        "Loan": {"name": "Loan", "description": "A loan"},
    },
}


def _transform(spec: str = SPEC, *, index: bool = True) -> dict:
    sv = SchemaView(SCHEMA)
    tr = ObjectTransformer(source_schemaview=sv, target_schemaview=SchemaView(SCHEMA))
    tr.create_transformer_specification(yaml.safe_load(spec))
    data = copy.deepcopy(DATA)
    if index:
        tr.index(data, "SchemaDef")
    return tr.map_object(data, source_type="SchemaDef")


def test_compact_simple_dict_scalar_indexes_and_maps() -> None:
    """A SimpleDict entry ``key: scalar`` does not crash index and maps its one non-key slot."""
    assert _transform(index=True) == EXPECTED


def test_compact_dict_collections_are_not_wrapped_in_a_list() -> None:
    """A dict-inlined multivalued slot stays a dict instead of becoming a one-element list."""
    out = _transform(index=False)
    assert isinstance(out["prefixes"], dict)
    assert isinstance(out["classes"], dict)
    assert out == EXPECTED


def test_cast_collection_as_multivalued_dict_keeps_dict() -> None:
    """An explicit MultiValuedDict cast keeps the dict collection."""
    spec = SPEC.replace("      classes:\n", "      classes:\n        cast_collection_as: MultiValuedDict\n")
    out = _transform(spec=spec, index=False)
    assert out["classes"] == EXPECTED["classes"]


@pytest.mark.parametrize("index", [False, True])
def test_dict_output_has_no_missing_key_slot(index: bool) -> None:
    """The collection key is written into the range class's key slot."""
    out = _transform(index=index)
    assert out["classes"]["Book"]["name"] == "Book"
    assert out["prefixes"]["ex"]["prefix_prefix"] == "ex"
