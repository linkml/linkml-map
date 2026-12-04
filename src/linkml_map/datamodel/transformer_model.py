from __future__ import annotations

import re
import sys
from datetime import (
    date,
    datetime,
    time
)
from decimal import Decimal
from enum import Enum
from typing import (
    Any,
    ClassVar,
    Literal,
    Optional,
    Union
)

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    RootModel,
    SerializationInfo,
    SerializerFunctionWrapHandler,
    field_validator,
    model_serializer
)


metamodel_version = "1.12.0"
version = "None"


class ConfiguredBaseModel(BaseModel):
    model_config = ConfigDict(
        serialize_by_alias = True,
        validate_by_name = True,
        validate_assignment = True,
        validate_default = True,
        extra = "forbid",
        arbitrary_types_allowed = True,
        use_enum_values = True,
        strict = False,
    )





class LinkMLMeta(RootModel):
    root: dict[str, Any] = {}
    model_config = ConfigDict(frozen=True)

    def __getattr__(self, key:str):
        return getattr(self.root, key)

    def __getitem__(self, key:str):
        return self.root[key]

    def __setitem__(self, key:str, value):
        self.root[key] = value

    def __contains__(self, key:str) -> bool:
        return key in self.root


linkml_meta = LinkMLMeta({'default_prefix': 'linkmlmap',
     'description': 'Datamodel for LinkML schema mappings and transformations.\n'
                    '\n'
                    'A mapper generates instances of a *target* data model from\n'
                    'instances of a *source* data model. This transformation '
                    'process\n'
                    'is guided by a *TransformationSpecification*.\n'
                    '\n'
                    'The specification is independent of any one method for '
                    'transforming\n'
                    'data. It allows different approaches, including:\n'
                    '\n'
                    '- direct implementation, transforming python or json objects\n'
                    '- translation of the specification into SQL commands, to '
                    'operate on relations\n'
                    '- translation of the specification into SPARQL CONSTRUCTs, to '
                    'operate on triples\n'
                    '- translation into another specification language, such as '
                    'R2RML',
     'id': 'https://w3id.org/linkml/transformer',
     'imports': ['linkml:types'],
     'name': 'linkml-map',
     'prefixes': {'STATO': {'prefix_prefix': 'STATO',
                            'prefix_reference': 'http://purl.obolibrary.org/obo/STATO_'},
                  'dcterms': {'prefix_prefix': 'dcterms',
                              'prefix_reference': 'http://purl.org/dc/terms/'},
                  'linkml': {'prefix_prefix': 'linkml',
                             'prefix_reference': 'https://w3id.org/linkml/'},
                  'linkmlmap': {'prefix_prefix': 'linkmlmap',
                                'prefix_reference': 'https://w3id.org/linkml/transformer/'},
                  'rdfs': {'prefix_prefix': 'rdfs',
                           'prefix_reference': 'http://www.w3.org/2000/01/rdf-schema#'},
                  'schema': {'prefix_prefix': 'schema',
                             'prefix_reference': 'http://schema.org/'},
                  'sh': {'prefix_prefix': 'sh',
                         'prefix_reference': 'http://www.w3.org/ns/shacl#'},
                  'sssom': {'prefix_prefix': 'sssom',
                            'prefix_reference': 'https://w3id.org/sssom/'}},
     'source_file': 'src/linkml_map/datamodel/transformer_model.yaml',
     'title': 'LinkML Map Data Model',
     'types': {'ClassReference': {'from_schema': 'https://w3id.org/linkml/transformer',
                                  'name': 'ClassReference',
                                  'typeof': 'string'},
               'EnumReference': {'from_schema': 'https://w3id.org/linkml/transformer',
                                 'name': 'EnumReference',
                                 'typeof': 'string'},
               'SlotReference': {'from_schema': 'https://w3id.org/linkml/transformer',
                                 'name': 'SlotReference',
                                 'typeof': 'string'}}} )

class CollectionType(str, Enum):
    SingleValued = "SingleValued"
    MultiValued = "MultiValued"
    MultiValuedList = "MultiValuedList"
    MultiValuedDict = "MultiValuedDict"


class SerializationSyntaxType(str, Enum):
    JSON = "JSON"
    YAML = "YAML"
    TURTLE = "TURTLE"


class AggregationType(str, Enum):
    SUM = "SUM"
    AVERAGE = "AVERAGE"
    COUNT = "COUNT"
    MIN = "MIN"
    MAX = "MAX"
    STD_DEV = "STD_DEV"
    VARIANCE = "VARIANCE"
    MEDIAN = "MEDIAN"
    MODE = "MODE"
    CUSTOM = "CUSTOM"
    SET = "SET"
    LIST = "LIST"
    ARRAY = "ARRAY"


class InvalidValueHandlingStrategy(str, Enum):
    IGNORE = "IGNORE"
    TREAT_AS_ZERO = "TREAT_AS_ZERO"
    ERROR_OUT = "ERROR_OUT"


class PivotDirectionType(str, Enum):
    MELT = "MELT"
    UNMELT = "UNMELT"



class SpecificationComponent(ConfiguredBaseModel):
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'abstract': True, 'from_schema': 'https://w3id.org/linkml/transformer'})

    description: Optional[str] = Field(default=None, description="""description of the specification component""", json_schema_extra = { "linkml_meta": {'domain_of': ['SpecificationComponent'], 'slot_uri': 'dcterms:description'} })
    implements: Optional[list[str]] = Field(default_factory=list, description="""A reference to a specification that this component implements.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SpecificationComponent']} })
    comments: Optional[list[str]] = Field(default_factory=list, description="""A list of comments about this component. Comments are free text, and may be used to provide additional information about the component, including instructions for its use.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SpecificationComponent'], 'slot_uri': 'rdfs:comment'} })


class TransformationSpecification(SpecificationComponent):
    """
    A collection of mappings between source and target classes
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'from_schema': 'https://w3id.org/linkml/transformer', 'tree_root': True})

    id: Optional[str] = Field(default=None, description="""Unique identifier for this transformation specification""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification', 'Agent'],
         'slot_uri': 'schema:identifier'} })
    title: Optional[str] = Field(default=None, description="""human readable title for this transformation specification""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification'], 'slot_uri': 'dcterms:title'} })
    publication_date: Optional[date] = Field(default=None, description="""date of publication of this transformation specification""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification'], 'slot_uri': 'dcterms:issued'} })
    license: Optional[str] = Field(default=None, description="""license under which this transformation specification is published""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification'], 'slot_uri': 'dcterms:license'} })
    version: Optional[str] = Field(default=None, description="""version of this transformation specification""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification', 'SchemaReference', 'Software'],
         'slot_uri': 'schema:version'} })
    prefixes: Optional[dict[str, KeyVal]] = Field(default_factory=dict, description="""maps prefixes to URL expansions""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification'], 'slot_uri': 'sh:declare'} })
    copy_directives: Optional[dict[str, CopyDirective]] = Field(default_factory=dict, description="""Directives controlling which elements of the source schema are copied into the target schema.""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification', 'ElementDerivation']} })
    source_schema: Optional[SchemaReference] = Field(default=None, description="""Reference to the schema that describes the source (input) objects.""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification']} })
    target_schema: Optional[SchemaReference] = Field(default=None, description="""Reference to the schema that describes the target (output) objects.""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification']} })
    source_schema_patches: Optional[Any] = Field(default=None, description="""Schema patches to apply to the source schema before transformation. Useful for adding foreign key relationships to auto-generated schemas. Uses LinkML schema YAML structure (classes, slots, attributes, etc.).""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification']} })
    creator: Optional[list[Union[Person,Organization,Software]]] = Field(default_factory=list, description="""A list of creators of this transformation specification""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification'], 'slot_uri': 'dcterms:creator'} })
    author: Optional[list[Union[Person,Organization,Software]]] = Field(default_factory=list, description="""A list of authors of this transformation specification""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification']} })
    reviewer: Optional[list[Union[Person,Organization,Software]]] = Field(default_factory=list, description="""A list of reviewers of this transformation specification""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification']} })
    mapping_method: Optional[str] = Field(default=None, description="""The method used to create this mapping, e.g. manual curation, automated mapping, etc.""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification']} })
    documentation: Optional[str] = Field(default=None, description="""URL or reference to documentation for the mapping specification""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification']} })
    content_url: Optional[str] = Field(default=None, description="""Reference to the actual content of the mapping specification""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification']} })
    mint_ids: Optional[bool] = Field(default=None, description="""Whether to synthesize an identifier from a hash of the record's content when the target class has an identifier slot that the class derivation does not derive. Defaults to false. An identifier that is neither derived nor minted is an error, and no records are produced. Overridden by the target class's entry in class_defaults, and by a class derivation's own mint_ids.""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification',
                       'ClassDefault',
                       'ClassDerivation']} })
    class_defaults: Optional[dict[str, Union[bool, ClassDefault]]] = Field(default_factory=dict, description="""Settings for every class derivation whose target is the named class, unless the derivation sets its own. Holds per-class policy settings only; derivation content belongs in class_derivations.""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification']} })
    class_derivations: Optional[list[ClassDerivation]] = Field(default_factory=list, description="""Instructions on how to derive a set of classes in the target schema from classes in the source schema.""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification',
                       'ObjectDerivation',
                       'SlotDerivation']} })
    enum_derivations: Optional[dict[str, EnumDerivation]] = Field(default_factory=dict, description="""Instructions on how to derive a set of enums in the target schema""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification']} })
    mapping_sets: Optional[dict[str, MappingSet]] = Field(default_factory=dict, description="""Experimental. Named mapping tables read from SSSOM/TSV files, which a slot derivation uses through mapped_by.""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification']} })
    slot_derivations: Optional[dict[str, SlotDerivation]] = Field(default_factory=dict, description="""Instructions on how to derive a set of top level slots in the target schema""", json_schema_extra = { "linkml_meta": {'deprecated': 'Not implemented. Top-level slot derivations lack deterministic '
                       "semantics because a slot's derivation depends on the class "
                       'context in which it appears — the same slot may need different '
                       'derivations in different classes. Use slot_derivations within '
                       'each ClassDerivation instead. See '
                       'https://github.com/linkml/linkml-map/issues/47',
         'domain_of': ['TransformationSpecification', 'ClassDerivation']} })
    description: Optional[str] = Field(default=None, description="""description of the specification component""", json_schema_extra = { "linkml_meta": {'domain_of': ['SpecificationComponent'], 'slot_uri': 'dcterms:description'} })
    implements: Optional[list[str]] = Field(default_factory=list, description="""A reference to a specification that this component implements.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SpecificationComponent']} })
    comments: Optional[list[str]] = Field(default_factory=list, description="""A list of comments about this component. Comments are free text, and may be used to provide additional information about the component, including instructions for its use.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SpecificationComponent'], 'slot_uri': 'rdfs:comment'} })

    @field_validator('class_derivations', mode='before')
    @classmethod
    def coerce_class_derivations(cls, v):
        """Accept dict input for backward compatibility and convert to list."""
        if isinstance(v, dict):
            result = []
            for key, cd in v.items():
                if isinstance(cd, dict):
                    cd.setdefault('name', key)
                elif hasattr(cd, 'name') and not cd.name:
                    cd.name = key
                result.append(cd)
            return result
        return v


class SchemaReference(ConfiguredBaseModel):
    """
    A reference to a LinkML schema, with optional version and locator metadata. Used by `source_schema` and `target_schema` on `TransformationSpecification`.
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'from_schema': 'https://w3id.org/linkml/transformer'})

    name: str = Field(default=..., description="""The name or identifier of the schema.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SchemaReference',
                       'ElementDerivation',
                       'ClassDefault',
                       'ObjectDerivation',
                       'SlotDerivation',
                       'EnumDerivation',
                       'PermissibleValueDerivation',
                       'MappingSet',
                       'Agent']} })
    version: Optional[str] = Field(default=None, description="""Version string for the schema (e.g. semver or date-based).""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification', 'SchemaReference', 'Software'],
         'slot_uri': 'schema:version'} })
    schema_uri: Optional[str] = Field(default=None, description="""The URI/IRI identifier of the schema (matches the schema's `id`).""", json_schema_extra = { "linkml_meta": {'domain_of': ['SchemaReference']} })
    source_file: Optional[str] = Field(default=None, description="""Optional file path or URL from which the schema can be loaded.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SchemaReference']} })


class ElementDerivation(SpecificationComponent):
    """
    An abstract grouping for classes that provide a specification of how to derive a target element from a source element.
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'abstract': True, 'from_schema': 'https://w3id.org/linkml/transformer'})

    name: str = Field(default=..., description="""Name of the element in the target schema""", json_schema_extra = { "linkml_meta": {'domain_of': ['SchemaReference',
                       'ElementDerivation',
                       'ClassDefault',
                       'ObjectDerivation',
                       'SlotDerivation',
                       'EnumDerivation',
                       'PermissibleValueDerivation',
                       'MappingSet',
                       'Agent']} })
    copy_directives: Optional[dict[str, CopyDirective]] = Field(default_factory=dict, description="""Directives controlling which sub-elements of the source element are copied into the derived target element.""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification', 'ElementDerivation']} })
    overrides: Optional[Any] = Field(default=None, description="""overrides source schema slots""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    is_a: Optional[str] = Field(default=None, description="""The parent element that the derived target element inherits from.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation'], 'slot_uri': 'linkml:is_a'} })
    mixins: Optional[list[str]] = Field(default_factory=list, description="""Mixin elements applied to the derived target element.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation'], 'slot_uri': 'linkml:mixins'} })
    value_mappings: Optional[dict[str, KeyVal]] = Field(default_factory=dict, description="""A mapping table that is applied directly to mappings, in order of precedence. Keys should always be quoted in YAML to prevent type coercion — unquoted true/false become booleans and bare numbers become integers, which will not match the stringified source value used for lookup. A slot's mappings take precedence over an enum derivation for the source slot's enum: the mapped value is not passed through that derivation.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    expression_mappings: Optional[dict[str, KeyVal]] = Field(default_factory=dict, description="""A mapping table where the values are expressions evaluated against source bindings. Looked up by the same key as value_mappings (the stringified source value). Keys should always be quoted (see value_mappings). If both value_mappings and expression_mappings are present, value_mappings takes precedence for keys that appear in both.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    expression_to_value_mappings: Optional[dict[str, KeyVal]] = Field(default_factory=dict, description="""A mapping table in which the keys are boolean expressions and the values are literal results. On enum derivations, used for scalar binning: each key is evaluated with value() bound to the incoming value, and the first truthy key's value is returned as the target permissible value. See issue #99.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    expression_to_expression_mappings: Optional[dict[str, KeyVal]] = Field(default_factory=dict, description="""A mapping table in which the keys and values are expressions""", json_schema_extra = { "linkml_meta": {'deprecated': 'Deprecated: use case() with and/or operators instead (#127). '
                       'Will be removed before 1.0.',
         'domain_of': ['ElementDerivation']} })
    mirror_source: Optional[bool] = Field(default=None, description="""If true, pass the source value through unchanged instead of transforming it.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    description: Optional[str] = Field(default=None, description="""description of the specification component""", json_schema_extra = { "linkml_meta": {'domain_of': ['SpecificationComponent'], 'slot_uri': 'dcterms:description'} })
    implements: Optional[list[str]] = Field(default_factory=list, description="""A reference to a specification that this component implements.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SpecificationComponent']} })
    comments: Optional[list[str]] = Field(default_factory=list, description="""A list of comments about this component. Comments are free text, and may be used to provide additional information about the component, including instructions for its use.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SpecificationComponent'], 'slot_uri': 'rdfs:comment'} })


class ClassDefault(ConfiguredBaseModel):
    """
    Settings applied to every class derivation that targets this class, unless the derivation sets its own.
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'from_schema': 'https://w3id.org/linkml/transformer'})

    name: str = Field(default=..., description="""Name of the class in the target schema""", json_schema_extra = { "linkml_meta": {'domain_of': ['SchemaReference',
                       'ElementDerivation',
                       'ClassDefault',
                       'ObjectDerivation',
                       'SlotDerivation',
                       'EnumDerivation',
                       'PermissibleValueDerivation',
                       'MappingSet',
                       'Agent']} })
    mint_ids: Optional[bool] = Field(default=None, description="""Whether derivations of this class mint content-hash identifiers. Takes precedence over the specification's mint_ids; a class derivation's own mint_ids takes precedence over this.""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification',
                       'ClassDefault',
                       'ClassDerivation']} })


class ClassDerivation(ElementDerivation):
    """
    A specification of how to derive a target class from a source class.
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'from_schema': 'https://w3id.org/linkml/transformer'})

    populated_from: Optional[str] = Field(default=None, description="""Source class to derive this target class from.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ClassDerivation',
                       'SlotDerivation',
                       'EnumDerivation',
                       'PermissibleValueDerivation']} })
    sources: Optional[list[str]] = Field(default_factory=list, description="""Deprecated. Use populated_from instead.""", json_schema_extra = { "linkml_meta": {'deprecated': 'Deprecated. Use populated_from instead. See '
                       'https://github.com/linkml/linkml-map/issues/193 for planned '
                       'list support in populated_from. Will be removed in a future '
                       'version.',
         'domain_of': ['ClassDerivation',
                       'SlotDerivation',
                       'EnumDerivation',
                       'PermissibleValueDerivation']} })
    joins: Optional[dict[str, AliasedClass]] = Field(default_factory=dict, description="""Additional classes to be joined to derive instances of the target class""", json_schema_extra = { "linkml_meta": {'comments': ['supports cross-table lookups via source_key/lookup_key or the '
                      'join_on field'],
         'domain_of': ['ClassDerivation']} })
    slot_derivations: Optional[dict[str, SlotDerivation]] = Field(default_factory=dict, description="""Instructions on how to derive the slots of this target class from source data.""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification', 'ClassDerivation']} })
    target_definition: Optional[Any] = Field(default=None, description="""LinkML class definition object for this slot.""", json_schema_extra = { "linkml_meta": {'comments': ['currently defined as Any to avoid coupling with metamodel'],
         'domain_of': ['ClassDerivation', 'SlotDerivation']} })
    filter_rows: Optional[str] = Field(default=None, description="""An expression evaluated on each source row, using the LinkML expression language. A row for which it is not true yields no object: no record at the top level, and no nested object under a slot.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ClassDerivation'], 'examples': [{'value': '{visit_code} == 3'}]} })
    pivot_operation: Optional[PivotOperation] = Field(default=None, description="""Configuration for pivot (unmelt) operations at class level""", json_schema_extra = { "linkml_meta": {'domain_of': ['ClassDerivation', 'SlotDerivation']} })
    mint_ids: Optional[bool] = Field(default=None, description="""Overrides the specification's mint_ids, and the target class's entry in class_defaults, for this class derivation. Set to false on classes whose identifiers other records reference, so a missing derivation is an error rather than a content hash.""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification',
                       'ClassDefault',
                       'ClassDerivation']} })
    name: str = Field(default=..., description="""Name of the element in the target schema""", json_schema_extra = { "linkml_meta": {'domain_of': ['SchemaReference',
                       'ElementDerivation',
                       'ClassDefault',
                       'ObjectDerivation',
                       'SlotDerivation',
                       'EnumDerivation',
                       'PermissibleValueDerivation',
                       'MappingSet',
                       'Agent']} })
    copy_directives: Optional[dict[str, CopyDirective]] = Field(default_factory=dict, description="""Directives controlling which sub-elements of the source element are copied into the derived target element.""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification', 'ElementDerivation']} })
    overrides: Optional[Any] = Field(default=None, description="""overrides source schema slots""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    is_a: Optional[str] = Field(default=None, description="""The parent element that the derived target element inherits from.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation'], 'slot_uri': 'linkml:is_a'} })
    mixins: Optional[list[str]] = Field(default_factory=list, description="""Mixin elements applied to the derived target element.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation'], 'slot_uri': 'linkml:mixins'} })
    value_mappings: Optional[dict[str, KeyVal]] = Field(default_factory=dict, description="""A mapping table that is applied directly to mappings, in order of precedence. Keys should always be quoted in YAML to prevent type coercion — unquoted true/false become booleans and bare numbers become integers, which will not match the stringified source value used for lookup. A slot's mappings take precedence over an enum derivation for the source slot's enum: the mapped value is not passed through that derivation.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    expression_mappings: Optional[dict[str, KeyVal]] = Field(default_factory=dict, description="""A mapping table where the values are expressions evaluated against source bindings. Looked up by the same key as value_mappings (the stringified source value). Keys should always be quoted (see value_mappings). If both value_mappings and expression_mappings are present, value_mappings takes precedence for keys that appear in both.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    expression_to_value_mappings: Optional[dict[str, KeyVal]] = Field(default_factory=dict, description="""A mapping table in which the keys are boolean expressions and the values are literal results. On enum derivations, used for scalar binning: each key is evaluated with value() bound to the incoming value, and the first truthy key's value is returned as the target permissible value. See issue #99.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    expression_to_expression_mappings: Optional[dict[str, KeyVal]] = Field(default_factory=dict, description="""A mapping table in which the keys and values are expressions""", json_schema_extra = { "linkml_meta": {'deprecated': 'Deprecated: use case() with and/or operators instead (#127). '
                       'Will be removed before 1.0.',
         'domain_of': ['ElementDerivation']} })
    mirror_source: Optional[bool] = Field(default=None, description="""If true, pass the source value through unchanged instead of transforming it.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    description: Optional[str] = Field(default=None, description="""description of the specification component""", json_schema_extra = { "linkml_meta": {'domain_of': ['SpecificationComponent'], 'slot_uri': 'dcterms:description'} })
    implements: Optional[list[str]] = Field(default_factory=list, description="""A reference to a specification that this component implements.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SpecificationComponent']} })
    comments: Optional[list[str]] = Field(default_factory=list, description="""A list of comments about this component. Comments are free text, and may be used to provide additional information about the component, including instructions for its use.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SpecificationComponent'], 'slot_uri': 'rdfs:comment'} })


class ObjectDerivation(ElementDerivation):
    """
    Deprecated. A nested derivation for constructing slot values that are class instances. Use list-based class_derivations instead.
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'deprecated': 'Use list-based class_derivations instead of nesting via '
                       'object_derivations. See '
                       'https://github.com/linkml/linkml-map/issues/112',
         'from_schema': 'https://w3id.org/linkml/transformer'})

    name: Optional[str] = Field(default=None, description="""Name of the element in the target schema""", json_schema_extra = { "linkml_meta": {'domain_of': ['SchemaReference',
                       'ElementDerivation',
                       'ClassDefault',
                       'ObjectDerivation',
                       'SlotDerivation',
                       'EnumDerivation',
                       'PermissibleValueDerivation',
                       'MappingSet',
                       'Agent']} })
    class_derivations: Optional[dict[str, ClassDerivation]] = Field(default_factory=dict, description="""Class derivations used to construct nested instances for this (deprecated) object derivation.""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification',
                       'ObjectDerivation',
                       'SlotDerivation']} })
    copy_directives: Optional[dict[str, CopyDirective]] = Field(default_factory=dict, description="""Directives controlling which sub-elements of the source element are copied into the derived target element.""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification', 'ElementDerivation']} })
    overrides: Optional[Any] = Field(default=None, description="""overrides source schema slots""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    is_a: Optional[str] = Field(default=None, description="""The parent element that the derived target element inherits from.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation'], 'slot_uri': 'linkml:is_a'} })
    mixins: Optional[list[str]] = Field(default_factory=list, description="""Mixin elements applied to the derived target element.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation'], 'slot_uri': 'linkml:mixins'} })
    value_mappings: Optional[dict[str, KeyVal]] = Field(default_factory=dict, description="""A mapping table that is applied directly to mappings, in order of precedence. Keys should always be quoted in YAML to prevent type coercion — unquoted true/false become booleans and bare numbers become integers, which will not match the stringified source value used for lookup. A slot's mappings take precedence over an enum derivation for the source slot's enum: the mapped value is not passed through that derivation.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    expression_mappings: Optional[dict[str, KeyVal]] = Field(default_factory=dict, description="""A mapping table where the values are expressions evaluated against source bindings. Looked up by the same key as value_mappings (the stringified source value). Keys should always be quoted (see value_mappings). If both value_mappings and expression_mappings are present, value_mappings takes precedence for keys that appear in both.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    expression_to_value_mappings: Optional[dict[str, KeyVal]] = Field(default_factory=dict, description="""A mapping table in which the keys are boolean expressions and the values are literal results. On enum derivations, used for scalar binning: each key is evaluated with value() bound to the incoming value, and the first truthy key's value is returned as the target permissible value. See issue #99.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    expression_to_expression_mappings: Optional[dict[str, KeyVal]] = Field(default_factory=dict, description="""A mapping table in which the keys and values are expressions""", json_schema_extra = { "linkml_meta": {'deprecated': 'Deprecated: use case() with and/or operators instead (#127). '
                       'Will be removed before 1.0.',
         'domain_of': ['ElementDerivation']} })
    mirror_source: Optional[bool] = Field(default=None, description="""If true, pass the source value through unchanged instead of transforming it.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    description: Optional[str] = Field(default=None, description="""description of the specification component""", json_schema_extra = { "linkml_meta": {'domain_of': ['SpecificationComponent'], 'slot_uri': 'dcterms:description'} })
    implements: Optional[list[str]] = Field(default_factory=list, description="""A reference to a specification that this component implements.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SpecificationComponent']} })
    comments: Optional[list[str]] = Field(default_factory=list, description="""A list of comments about this component. Comments are free text, and may be used to provide additional information about the component, including instructions for its use.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SpecificationComponent'], 'slot_uri': 'rdfs:comment'} })


class AliasedClass(ConfiguredBaseModel):
    """
    alias-class key value pairs for classes
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'from_schema': 'https://w3id.org/linkml/transformer'})

    alias: str = Field(default=..., description="""name of the class to be aliased""", json_schema_extra = { "linkml_meta": {'domain_of': ['AliasedClass']} })
    class_named: Optional[str] = Field(default=None, description="""local alias for the class""", json_schema_extra = { "linkml_meta": {'domain_of': ['AliasedClass']} })
    source_key: Optional[str] = Field(default=None, description="""column in the primary (populated_from) table used as the join key""", json_schema_extra = { "linkml_meta": {'domain_of': ['AliasedClass']} })
    lookup_key: Optional[str] = Field(default=None, description="""column in the secondary (joined) table used as the join key""", json_schema_extra = { "linkml_meta": {'domain_of': ['AliasedClass']} })
    join_on: Optional[str] = Field(default=None, description="""shorthand for source_key and lookup_key when both share the same column name""", json_schema_extra = { "linkml_meta": {'domain_of': ['AliasedClass']} })


class SlotDerivation(ElementDerivation):
    """
    A specification of how to derive the value of a target slot from a source slot
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'from_schema': 'https://w3id.org/linkml/transformer'})

    name: str = Field(default=..., description="""Target slot name""", json_schema_extra = { "linkml_meta": {'domain_of': ['SchemaReference',
                       'ElementDerivation',
                       'ClassDefault',
                       'ObjectDerivation',
                       'SlotDerivation',
                       'EnumDerivation',
                       'PermissibleValueDerivation',
                       'MappingSet',
                       'Agent']} })
    populated_from: Optional[str] = Field(default=None, description="""Source slot to derive this target slot from.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ClassDerivation',
                       'SlotDerivation',
                       'EnumDerivation',
                       'PermissibleValueDerivation']} })
    sources: Optional[list[str]] = Field(default_factory=list, description="""Deprecated. Use populated_from instead.""", json_schema_extra = { "linkml_meta": {'deprecated': 'Deprecated. Use populated_from instead. See '
                       'https://github.com/linkml/linkml-map/issues/193 for planned '
                       'list support in populated_from. Will be removed in a future '
                       'version.',
         'domain_of': ['ClassDerivation',
                       'SlotDerivation',
                       'EnumDerivation',
                       'PermissibleValueDerivation']} })
    class_derivations: Optional[list[ClassDerivation]] = Field(default_factory=list, description="""Instructions on how to derive nested class instances for this slot. Each entry specifies how to construct an instance of a target class from source data. For multivalued slots, each entry produces one object in the resulting list.""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification',
                       'ObjectDerivation',
                       'SlotDerivation']} })
    object_derivations: Optional[list[ObjectDerivation]] = Field(default_factory=list, description="""Deprecated. Use list-based class_derivations instead. One or more object derivations used to construct the slot value(s), which must be instances of a class.""", json_schema_extra = { "linkml_meta": {'deprecated': 'Use list-based class_derivations instead of nesting via '
                       'object_derivations. See '
                       'https://github.com/linkml/linkml-map/issues/112',
         'domain_of': ['SlotDerivation']} })
    derived_from: Optional[list[str]] = Field(default_factory=list, description="""Deprecated. This field is ignored by the runtime and will be removed. It was intended to list source slots feeding into an expr-based derivation, but this information is fully derivable from the expr itself.""", json_schema_extra = { "linkml_meta": {'deprecated': 'This field is fully derivable from expr and is not used by the '
                       'runtime. It will be removed in a future version.',
         'domain_of': ['SlotDerivation']} })
    expr: Optional[str] = Field(default=None, description="""An expression to be evaluated on the source object to derive the target slot. Should be specified using the LinkML expression language.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SlotDerivation',
                       'EnumDerivation',
                       'PermissibleValueDerivation']} })
    value: Optional[Any] = Field(default=None, description="""A constant value to assign to the target slot.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SlotDerivation', 'KeyVal']} })
    missing_values: Optional[list[Any]] = Field(default_factory=list, description="""Source values to treat as missing and emit as null instead of the literal value — e.g. sentinel codes like -9, 99, or 999 meaning \"not collected\". Accepts a single value or a list.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SlotDerivation']} })
    value_if_missing: Optional[Any] = Field(default=None, description="""The value to emit when the populated_from source value is missing: an empty cell, an absent column, or a code nulled by missing_values. It is a target value, so value_mappings and offset don't apply to it.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SlotDerivation']} })
    value_if_unmapped: Optional[Any] = Field(default=None, description="""The value to emit when a present source value matches no key in value_mappings or expression_mappings. Without it, such a value comes out null.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SlotDerivation']} })
    mapped_by: Optional[list[str]] = Field(default_factory=list, description="""Experimental. The name of a mapping set that maps the source value to the target value, or a list of them applied in order, each to the result of the one before. Applied when value_mappings and expression_mappings have no entry for the value. A value with no mapping is unmapped: it takes value_if_unmapped, or comes out null.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SlotDerivation']} })
    range: Optional[str] = Field(default=None, description="""The range (value type) to assign to the derived target slot, overriding the range inferred from the source.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SlotDerivation'], 'slot_uri': 'linkml:range'} })
    unit_conversion: Optional[UnitConversionConfiguration] = Field(default=None, description="""Configuration for converting the source value's unit of measure when deriving this slot.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SlotDerivation']} })
    inverse_of: Optional[Inverse] = Field(default=None, description="""Used to specify a class-slot tuple that is the inverse of the derived/target slot. This is used primarily for mapping to relational databases or formalisms that do not allow multiple values. The class representing the repeated element has a foreign key slot inserted in that 'back references' the original multivalued slot.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SlotDerivation']} })
    hide: Optional[bool] = Field(default=None, description="""True if this is suppressed""", json_schema_extra = { "linkml_meta": {'domain_of': ['SlotDerivation',
                       'EnumDerivation',
                       'PermissibleValueDerivation']} })
    type_designator: Optional[bool] = Field(default=None, description="""True if this target slot designates the type (class) of the instance, analogous to LinkML's designates_type.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SlotDerivation']} })
    target_definition: Optional[Any] = Field(default=None, description="""LinkML definition object for this slot.""", json_schema_extra = { "linkml_meta": {'comments': ['currently defined as Any to avoid coupling with metamodel'],
         'domain_of': ['ClassDerivation', 'SlotDerivation']} })
    cast_collection_as: Optional[CollectionType] = Field(default=None, description="""Coerce the derived slot's collection form (for example single-valued, list, or dictionary).""", json_schema_extra = { "linkml_meta": {'domain_of': ['SlotDerivation']} })
    dictionary_key: Optional[str] = Field(default=None, description="""When the derived value is a list of objects, the slot whose value is used as the key to index them into a dictionary.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SlotDerivation']} })
    stringification: Optional[StringificationConfiguration] = Field(default=None, description="""Configuration for combining multiple values into a single string value.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SlotDerivation']} })
    aggregation_operation: Optional[AggregationOperation] = Field(default=None, description="""An aggregation operation that reduces multiple source values into this slot's value.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SlotDerivation']} })
    pivot_operation: Optional[PivotOperation] = Field(default=None, description="""Configuration for pivot (melt) operations producing this slot""", json_schema_extra = { "linkml_meta": {'domain_of': ['ClassDerivation', 'SlotDerivation']} })
    offset: Optional[Offset] = Field(default=None, description="""Configuration for calculating a value by applying an offset to a baseline value. The baseline value comes from the slot's populated_from field. This is commonly used for longitudinal data where measurements are recorded relative to a baseline. For example, calculating age_at_visit from age + (days * 1/365).""", json_schema_extra = { "linkml_meta": {'domain_of': ['SlotDerivation']} })
    copy_directives: Optional[dict[str, CopyDirective]] = Field(default_factory=dict, description="""Directives controlling which sub-elements of the source element are copied into the derived target element.""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification', 'ElementDerivation']} })
    overrides: Optional[Any] = Field(default=None, description="""overrides source schema slots""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    is_a: Optional[str] = Field(default=None, description="""The parent element that the derived target element inherits from.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation'], 'slot_uri': 'linkml:is_a'} })
    mixins: Optional[list[str]] = Field(default_factory=list, description="""Mixin elements applied to the derived target element.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation'], 'slot_uri': 'linkml:mixins'} })
    value_mappings: Optional[dict[str, KeyVal]] = Field(default_factory=dict, description="""A mapping table that is applied directly to mappings, in order of precedence. Keys should always be quoted in YAML to prevent type coercion — unquoted true/false become booleans and bare numbers become integers, which will not match the stringified source value used for lookup. A slot's mappings take precedence over an enum derivation for the source slot's enum: the mapped value is not passed through that derivation.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    expression_mappings: Optional[dict[str, KeyVal]] = Field(default_factory=dict, description="""A mapping table where the values are expressions evaluated against source bindings. Looked up by the same key as value_mappings (the stringified source value). Keys should always be quoted (see value_mappings). If both value_mappings and expression_mappings are present, value_mappings takes precedence for keys that appear in both.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    expression_to_value_mappings: Optional[dict[str, KeyVal]] = Field(default_factory=dict, description="""A mapping table in which the keys are boolean expressions and the values are literal results. On enum derivations, used for scalar binning: each key is evaluated with value() bound to the incoming value, and the first truthy key's value is returned as the target permissible value. See issue #99.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    expression_to_expression_mappings: Optional[dict[str, KeyVal]] = Field(default_factory=dict, description="""A mapping table in which the keys and values are expressions""", json_schema_extra = { "linkml_meta": {'deprecated': 'Deprecated: use case() with and/or operators instead (#127). '
                       'Will be removed before 1.0.',
         'domain_of': ['ElementDerivation']} })
    mirror_source: Optional[bool] = Field(default=None, description="""If true, pass the source value through unchanged instead of transforming it.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    description: Optional[str] = Field(default=None, description="""description of the specification component""", json_schema_extra = { "linkml_meta": {'domain_of': ['SpecificationComponent'], 'slot_uri': 'dcterms:description'} })
    implements: Optional[list[str]] = Field(default_factory=list, description="""A reference to a specification that this component implements.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SpecificationComponent']} })
    comments: Optional[list[str]] = Field(default_factory=list, description="""A list of comments about this component. Comments are free text, and may be used to provide additional information about the component, including instructions for its use.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SpecificationComponent'], 'slot_uri': 'rdfs:comment'} })

    @field_validator('missing_values', mode='before')
    @classmethod
    def coerce_missing_values(cls, v):
        """Accept a single scalar as shorthand for a one-element list."""
        if v is None or isinstance(v, list):
            return v
        return [v]


class EnumDerivation(ElementDerivation):
    """
    A specification of how to derive the value of a target enum from a source enum
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'from_schema': 'https://w3id.org/linkml/transformer'})

    name: str = Field(default=..., description="""Target enum name""", json_schema_extra = { "linkml_meta": {'domain_of': ['SchemaReference',
                       'ElementDerivation',
                       'ClassDefault',
                       'ObjectDerivation',
                       'SlotDerivation',
                       'EnumDerivation',
                       'PermissibleValueDerivation',
                       'MappingSet',
                       'Agent']} })
    populated_from: Optional[str] = Field(default=None, description="""Source enum to derive this target enum from.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ClassDerivation',
                       'SlotDerivation',
                       'EnumDerivation',
                       'PermissibleValueDerivation']} })
    sources: Optional[list[str]] = Field(default_factory=list, description="""Deprecated. Use populated_from instead.""", json_schema_extra = { "linkml_meta": {'deprecated': 'Deprecated. Use populated_from instead. See '
                       'https://github.com/linkml/linkml-map/issues/193 for planned '
                       'list support in populated_from. Will be removed in a future '
                       'version.',
         'domain_of': ['ClassDerivation',
                       'SlotDerivation',
                       'EnumDerivation',
                       'PermissibleValueDerivation']} })
    expr: Optional[str] = Field(default=None, description="""An expression to be evaluated on the source object to derive the target slot. Should be specified using the LinkML expression language.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SlotDerivation',
                       'EnumDerivation',
                       'PermissibleValueDerivation']} })
    hide: Optional[bool] = Field(default=None, description="""True if this is suppressed""", json_schema_extra = { "linkml_meta": {'domain_of': ['SlotDerivation',
                       'EnumDerivation',
                       'PermissibleValueDerivation']} })
    permissible_value_derivations: Optional[dict[str, PermissibleValueDerivation]] = Field(default_factory=dict, description="""Instructions on how to derive a set of PVs in the target schema""", json_schema_extra = { "linkml_meta": {'domain_of': ['EnumDerivation']} })
    copy_directives: Optional[dict[str, CopyDirective]] = Field(default_factory=dict, description="""Directives controlling which sub-elements of the source element are copied into the derived target element.""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification', 'ElementDerivation']} })
    overrides: Optional[Any] = Field(default=None, description="""overrides source schema slots""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    is_a: Optional[str] = Field(default=None, description="""The parent element that the derived target element inherits from.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation'], 'slot_uri': 'linkml:is_a'} })
    mixins: Optional[list[str]] = Field(default_factory=list, description="""Mixin elements applied to the derived target element.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation'], 'slot_uri': 'linkml:mixins'} })
    value_mappings: Optional[dict[str, KeyVal]] = Field(default_factory=dict, description="""A mapping table that is applied directly to mappings, in order of precedence. Keys should always be quoted in YAML to prevent type coercion — unquoted true/false become booleans and bare numbers become integers, which will not match the stringified source value used for lookup. A slot's mappings take precedence over an enum derivation for the source slot's enum: the mapped value is not passed through that derivation.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    expression_mappings: Optional[dict[str, KeyVal]] = Field(default_factory=dict, description="""A mapping table where the values are expressions evaluated against source bindings. Looked up by the same key as value_mappings (the stringified source value). Keys should always be quoted (see value_mappings). If both value_mappings and expression_mappings are present, value_mappings takes precedence for keys that appear in both.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    expression_to_value_mappings: Optional[dict[str, KeyVal]] = Field(default_factory=dict, description="""A mapping table in which the keys are boolean expressions and the values are literal results. On enum derivations, used for scalar binning: each key is evaluated with value() bound to the incoming value, and the first truthy key's value is returned as the target permissible value. See issue #99.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    expression_to_expression_mappings: Optional[dict[str, KeyVal]] = Field(default_factory=dict, description="""A mapping table in which the keys and values are expressions""", json_schema_extra = { "linkml_meta": {'deprecated': 'Deprecated: use case() with and/or operators instead (#127). '
                       'Will be removed before 1.0.',
         'domain_of': ['ElementDerivation']} })
    mirror_source: Optional[bool] = Field(default=None, description="""If true, pass the source value through unchanged instead of transforming it.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    description: Optional[str] = Field(default=None, description="""description of the specification component""", json_schema_extra = { "linkml_meta": {'domain_of': ['SpecificationComponent'], 'slot_uri': 'dcterms:description'} })
    implements: Optional[list[str]] = Field(default_factory=list, description="""A reference to a specification that this component implements.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SpecificationComponent']} })
    comments: Optional[list[str]] = Field(default_factory=list, description="""A list of comments about this component. Comments are free text, and may be used to provide additional information about the component, including instructions for its use.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SpecificationComponent'], 'slot_uri': 'rdfs:comment'} })


class PermissibleValueDerivation(ElementDerivation):
    """
    A specification of how to derive the value of a PV from a source enum
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'from_schema': 'https://w3id.org/linkml/transformer',
         'todos': ['this is currently under-specified. We will need boolean '
                   'combinators to express if-then-else']})

    name: str = Field(default=..., description="""Target permissible value text""", json_schema_extra = { "linkml_meta": {'domain_of': ['SchemaReference',
                       'ElementDerivation',
                       'ClassDefault',
                       'ObjectDerivation',
                       'SlotDerivation',
                       'EnumDerivation',
                       'PermissibleValueDerivation',
                       'MappingSet',
                       'Agent']} })
    expr: Optional[str] = Field(default=None, description="""An expression evaluated on the source object to derive this permissible value. Should be specified using the LinkML expression language.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SlotDerivation',
                       'EnumDerivation',
                       'PermissibleValueDerivation']} })
    populated_from: Optional[list[str]] = Field(default_factory=list, description="""Source permissible value(s) that map to this target permissible value. Accepts a single value or a list; scalar input is normalized to a one-element list at load time.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ClassDerivation',
                       'SlotDerivation',
                       'EnumDerivation',
                       'PermissibleValueDerivation']} })
    sources: Optional[list[str]] = Field(default_factory=list, description="""Deprecated. Use populated_from instead.""", json_schema_extra = { "linkml_meta": {'deprecated': 'Deprecated. Use populated_from instead, which now accepts a '
                       'list. See https://github.com/linkml/linkml-map/issues/193. '
                       'Will be removed in a future version.',
         'domain_of': ['ClassDerivation',
                       'SlotDerivation',
                       'EnumDerivation',
                       'PermissibleValueDerivation']} })
    hide: Optional[bool] = Field(default=None, description="""True if this is suppressed""", json_schema_extra = { "linkml_meta": {'domain_of': ['SlotDerivation',
                       'EnumDerivation',
                       'PermissibleValueDerivation']} })
    copy_directives: Optional[dict[str, CopyDirective]] = Field(default_factory=dict, description="""Directives controlling which sub-elements of the source element are copied into the derived target element.""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification', 'ElementDerivation']} })
    overrides: Optional[Any] = Field(default=None, description="""overrides source schema slots""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    is_a: Optional[str] = Field(default=None, description="""The parent element that the derived target element inherits from.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation'], 'slot_uri': 'linkml:is_a'} })
    mixins: Optional[list[str]] = Field(default_factory=list, description="""Mixin elements applied to the derived target element.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation'], 'slot_uri': 'linkml:mixins'} })
    value_mappings: Optional[dict[str, KeyVal]] = Field(default_factory=dict, description="""A mapping table that is applied directly to mappings, in order of precedence. Keys should always be quoted in YAML to prevent type coercion — unquoted true/false become booleans and bare numbers become integers, which will not match the stringified source value used for lookup. A slot's mappings take precedence over an enum derivation for the source slot's enum: the mapped value is not passed through that derivation.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    expression_mappings: Optional[dict[str, KeyVal]] = Field(default_factory=dict, description="""A mapping table where the values are expressions evaluated against source bindings. Looked up by the same key as value_mappings (the stringified source value). Keys should always be quoted (see value_mappings). If both value_mappings and expression_mappings are present, value_mappings takes precedence for keys that appear in both.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    expression_to_value_mappings: Optional[dict[str, KeyVal]] = Field(default_factory=dict, description="""A mapping table in which the keys are boolean expressions and the values are literal results. On enum derivations, used for scalar binning: each key is evaluated with value() bound to the incoming value, and the first truthy key's value is returned as the target permissible value. See issue #99.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    expression_to_expression_mappings: Optional[dict[str, KeyVal]] = Field(default_factory=dict, description="""A mapping table in which the keys and values are expressions""", json_schema_extra = { "linkml_meta": {'deprecated': 'Deprecated: use case() with and/or operators instead (#127). '
                       'Will be removed before 1.0.',
         'domain_of': ['ElementDerivation']} })
    mirror_source: Optional[bool] = Field(default=None, description="""If true, pass the source value through unchanged instead of transforming it.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    description: Optional[str] = Field(default=None, description="""description of the specification component""", json_schema_extra = { "linkml_meta": {'domain_of': ['SpecificationComponent'], 'slot_uri': 'dcterms:description'} })
    implements: Optional[list[str]] = Field(default_factory=list, description="""A reference to a specification that this component implements.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SpecificationComponent']} })
    comments: Optional[list[str]] = Field(default_factory=list, description="""A list of comments about this component. Comments are free text, and may be used to provide additional information about the component, including instructions for its use.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SpecificationComponent'], 'slot_uri': 'rdfs:comment'} })


class PrefixDerivation(ElementDerivation):
    """
    A specification of how to derive a target prefix declaration. Currently a placeholder with no additional fields.
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'from_schema': 'https://w3id.org/linkml/transformer'})

    name: str = Field(default=..., description="""Name of the element in the target schema""", json_schema_extra = { "linkml_meta": {'domain_of': ['SchemaReference',
                       'ElementDerivation',
                       'ClassDefault',
                       'ObjectDerivation',
                       'SlotDerivation',
                       'EnumDerivation',
                       'PermissibleValueDerivation',
                       'MappingSet',
                       'Agent']} })
    copy_directives: Optional[dict[str, CopyDirective]] = Field(default_factory=dict, description="""Directives controlling which sub-elements of the source element are copied into the derived target element.""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification', 'ElementDerivation']} })
    overrides: Optional[Any] = Field(default=None, description="""overrides source schema slots""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    is_a: Optional[str] = Field(default=None, description="""The parent element that the derived target element inherits from.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation'], 'slot_uri': 'linkml:is_a'} })
    mixins: Optional[list[str]] = Field(default_factory=list, description="""Mixin elements applied to the derived target element.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation'], 'slot_uri': 'linkml:mixins'} })
    value_mappings: Optional[dict[str, KeyVal]] = Field(default_factory=dict, description="""A mapping table that is applied directly to mappings, in order of precedence. Keys should always be quoted in YAML to prevent type coercion — unquoted true/false become booleans and bare numbers become integers, which will not match the stringified source value used for lookup. A slot's mappings take precedence over an enum derivation for the source slot's enum: the mapped value is not passed through that derivation.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    expression_mappings: Optional[dict[str, KeyVal]] = Field(default_factory=dict, description="""A mapping table where the values are expressions evaluated against source bindings. Looked up by the same key as value_mappings (the stringified source value). Keys should always be quoted (see value_mappings). If both value_mappings and expression_mappings are present, value_mappings takes precedence for keys that appear in both.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    expression_to_value_mappings: Optional[dict[str, KeyVal]] = Field(default_factory=dict, description="""A mapping table in which the keys are boolean expressions and the values are literal results. On enum derivations, used for scalar binning: each key is evaluated with value() bound to the incoming value, and the first truthy key's value is returned as the target permissible value. See issue #99.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    expression_to_expression_mappings: Optional[dict[str, KeyVal]] = Field(default_factory=dict, description="""A mapping table in which the keys and values are expressions""", json_schema_extra = { "linkml_meta": {'deprecated': 'Deprecated: use case() with and/or operators instead (#127). '
                       'Will be removed before 1.0.',
         'domain_of': ['ElementDerivation']} })
    mirror_source: Optional[bool] = Field(default=None, description="""If true, pass the source value through unchanged instead of transforming it.""", json_schema_extra = { "linkml_meta": {'domain_of': ['ElementDerivation']} })
    description: Optional[str] = Field(default=None, description="""description of the specification component""", json_schema_extra = { "linkml_meta": {'domain_of': ['SpecificationComponent'], 'slot_uri': 'dcterms:description'} })
    implements: Optional[list[str]] = Field(default_factory=list, description="""A reference to a specification that this component implements.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SpecificationComponent']} })
    comments: Optional[list[str]] = Field(default_factory=list, description="""A list of comments about this component. Comments are free text, and may be used to provide additional information about the component, including instructions for its use.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SpecificationComponent'], 'slot_uri': 'rdfs:comment'} })


class UnitConversionConfiguration(ConfiguredBaseModel):
    """
    Configuration for converting a slot value from a source unit of measure to a target unit during transformation.
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'from_schema': 'https://w3id.org/linkml/transformer'})

    target_unit: Optional[str] = Field(default=None, description="""The unit to convert the value into. If omitted, the source unit is used unchanged.""", json_schema_extra = { "linkml_meta": {'domain_of': ['UnitConversionConfiguration']} })
    target_unit_scheme: Optional[str] = Field(default=None, description="""The unit scheme or system identifying target_unit (for example ucum).""", json_schema_extra = { "linkml_meta": {'domain_of': ['UnitConversionConfiguration'], 'examples': [{'value': 'ucum'}]} })
    source_unit: Optional[str] = Field(default=None, description="""The unit the source value is expressed in. Cross-checked against any unit declared on the source slot in the schema.""", json_schema_extra = { "linkml_meta": {'domain_of': ['UnitConversionConfiguration']} })
    source_unit_scheme: Optional[str] = Field(default=None, description="""The unit scheme or system identifying source_unit (for example ucum).""", json_schema_extra = { "linkml_meta": {'domain_of': ['UnitConversionConfiguration'], 'examples': [{'value': 'ucum'}]} })
    source_unit_slot: Optional[str] = Field(default=None, description="""For structured value-and-unit source input, the key within the source value that holds the unit.""", json_schema_extra = { "linkml_meta": {'domain_of': ['UnitConversionConfiguration']} })
    source_magnitude_slot: Optional[str] = Field(default=None, description="""For structured value-and-unit source input, the key within the source value that holds the numeric magnitude.""", json_schema_extra = { "linkml_meta": {'domain_of': ['UnitConversionConfiguration']} })
    target_unit_slot: Optional[str] = Field(default=None, description="""When emitting structured output, the key to write the target unit into.""", json_schema_extra = { "linkml_meta": {'domain_of': ['UnitConversionConfiguration']} })
    target_magnitude_slot: Optional[str] = Field(default=None, description="""When emitting structured output, the key to write the converted magnitude into. Its presence makes the result a structured value rather than a bare number.""", json_schema_extra = { "linkml_meta": {'domain_of': ['UnitConversionConfiguration']} })
    none_if_non_numeric: Optional[bool] = Field(default=None, description="""If true, return None when the source value cannot be coerced to a numeric type instead of raising an error. This is an explicit opt-in for columns that contain non-numeric coded values (e.g. 'A', 'M') mixed with numeric data.""", json_schema_extra = { "linkml_meta": {'domain_of': ['UnitConversionConfiguration']} })


class Offset(ConfiguredBaseModel):
    """
    Configuration for calculating a value by applying an offset to a baseline value. The baseline value comes from the slot's populated_from field. This is commonly used for longitudinal data where measurements are recorded relative to a baseline. For example, calculating age_at_visit from age + (days * 1/365).
    The calculation is: result = baseline ± (offset_value * offset_field_value) where baseline comes from populated_from.
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'from_schema': 'https://w3id.org/linkml/transformer'})

    offset_value: float = Field(default=..., description="""Multiplier applied to the offset field value. For example, use 1/365 (or 0.00273973) to convert days to years, or 1/12 (or 0.0833333) to convert months to years.""", json_schema_extra = { "linkml_meta": {'domain_of': ['Offset']} })
    offset_field: str = Field(default=..., description="""Name of the field in the source object that contains the offset amount. This value will be multiplied by offset_value.""", json_schema_extra = { "linkml_meta": {'domain_of': ['Offset']} })
    offset_reverse: Optional[bool] = Field(default=None, description="""If true, subtract the offset from the baseline (baseline - offset). If false, add the offset to the baseline (baseline + offset). Defaults to false (addition).""", json_schema_extra = { "linkml_meta": {'domain_of': ['Offset']} })


class StringificationConfiguration(ConfiguredBaseModel):
    """
    Configuration for collapsing multiple values into a single delimited or serialized string value.
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'from_schema': 'https://w3id.org/linkml/transformer'})

    delimiter: Optional[str] = Field(default=None, description="""Delimiter used to join multiple values into a single string.""", json_schema_extra = { "linkml_meta": {'domain_of': ['StringificationConfiguration'],
         'examples': [{'value': ','}, {'value': '|'}, {'value': ';'}]} })
    reversed: Optional[bool] = Field(default=None, description="""If true, reverse the operation, splitting a delimited or serialized string back into multiple values.""", json_schema_extra = { "linkml_meta": {'domain_of': ['StringificationConfiguration']} })
    over_slots: Optional[list[str]] = Field(default_factory=list, description="""The source slots whose values are combined into the stringified result.""", json_schema_extra = { "linkml_meta": {'domain_of': ['StringificationConfiguration']} })
    syntax: Optional[SerializationSyntaxType] = Field(default=None, description="""Serialization syntax used to stringify the values when no delimiter is given.""", json_schema_extra = { "linkml_meta": {'domain_of': ['StringificationConfiguration'],
         'examples': [{'value': 'json'}, {'value': 'yaml'}]} })


class Inverse(ConfiguredBaseModel):
    """
    Used for back references in mapping to relational model
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'aliases': ['backref', 'back_references'],
         'from_schema': 'https://w3id.org/linkml/transformer'})

    slot_name: Optional[str] = Field(default=None, description="""Name of the slot on the referenced class that back-references the derived slot.""", json_schema_extra = { "linkml_meta": {'domain_of': ['Inverse']} })
    class_name: Optional[str] = Field(default=None, description="""Name of the class that holds the back-reference (foreign key) slot.""", json_schema_extra = { "linkml_meta": {'domain_of': ['Inverse']} })


class TransformationOperation(ConfiguredBaseModel):
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'abstract': True, 'from_schema': 'https://w3id.org/linkml/transformer'})

    pass


class AggregationOperation(TransformationOperation):
    """
    An operation that reduces multiple input values to a single value using an aggregation function such as sum, average, or count.
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'from_schema': 'https://w3id.org/linkml/transformer'})

    operator: AggregationType = Field(default=..., description="""The aggregation function to apply (for example SUM, AVERAGE, COUNT).""", json_schema_extra = { "linkml_meta": {'domain_of': ['AggregationOperation']} })
    null_handling: Optional[InvalidValueHandlingStrategy] = Field(default=None, description="""How to handle null values encountered during aggregation.""", json_schema_extra = { "linkml_meta": {'domain_of': ['AggregationOperation', 'GroupingOperation']} })
    invalid_value_handling: Optional[InvalidValueHandlingStrategy] = Field(default=None, description="""How to handle values that cannot be interpreted as valid input to the aggregation.""", json_schema_extra = { "linkml_meta": {'domain_of': ['AggregationOperation']} })


class GroupingOperation(TransformationOperation):
    """
    An operation that groups source rows prior to aggregation.
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'from_schema': 'https://w3id.org/linkml/transformer'})

    null_handling: Optional[InvalidValueHandlingStrategy] = Field(default=None, description="""How to handle null values when grouping.""", json_schema_extra = { "linkml_meta": {'domain_of': ['AggregationOperation', 'GroupingOperation']} })


class PivotOperation(TransformationOperation):
    """
    An operation that reshapes data between wide and long (EAV) representations, i.e. melt (wide to long) and unmelt (long to wide).
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'aliases': ['melt/unmelt', 'reification/dereification'],
         'from_schema': 'https://w3id.org/linkml/transformer'})

    direction: PivotDirectionType = Field(default=..., description="""Whether to MELT (wide to long) or UNMELT (long to wide).""", json_schema_extra = { "linkml_meta": {'domain_of': ['PivotOperation']} })
    variable_slot: Optional[str] = Field(default="variable", description="""Slot to use for the variable column in the melted/long representation. In EAV this is the name of the 'A' variable""", json_schema_extra = { "linkml_meta": {'aliases': ['var_name'],
         'domain_of': ['PivotOperation'],
         'ifabsent': 'string(variable)'} })
    value_slot: Optional[str] = Field(default="value", description="""Slot to use for the value column in the melted/long representation. In EAV this is the name of the 'V' variable""", json_schema_extra = { "linkml_meta": {'aliases': ['value_name'],
         'domain_of': ['PivotOperation'],
         'ifabsent': 'string(value)'} })
    unmelt_to_class: Optional[str] = Field(default=None, description="""In an unmelt operation, attributes (which are values in the long/melted/EAV representation) must conform to valid attributes in this class""", json_schema_extra = { "linkml_meta": {'domain_of': ['PivotOperation']} })
    unmelt_to_slots: Optional[list[str]] = Field(default_factory=list, description="""For an unmelt operation, the target wide-format slots to populate from the long/EAV rows.""", json_schema_extra = { "linkml_meta": {'domain_of': ['PivotOperation']} })
    unit_slot: Optional[str] = Field(default=None, description="""Optional slot containing unit information for {variable}_{unit} naming""", json_schema_extra = { "linkml_meta": {'domain_of': ['PivotOperation']} })
    slot_name_template: Optional[str] = Field(default="{variable}", description="""Template for generating target slot names. Supports {variable} and {unit}.""", json_schema_extra = { "linkml_meta": {'domain_of': ['PivotOperation'], 'ifabsent': 'string({variable})'} })
    source_slots: Optional[list[str]] = Field(default_factory=list, description="""For MELT, the list of wide-format slots to melt""", json_schema_extra = { "linkml_meta": {'domain_of': ['PivotOperation']} })
    id_slots: Optional[list[str]] = Field(default_factory=list, description="""Slots that identify the entity (not pivoted)""", json_schema_extra = { "linkml_meta": {'domain_of': ['PivotOperation']} })


class KeyVal(ConfiguredBaseModel):
    """
    A generic key-value pair.
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'from_schema': 'https://w3id.org/linkml/transformer'})

    key: str = Field(default=..., description="""The key.""", json_schema_extra = { "linkml_meta": {'domain_of': ['KeyVal']} })
    value: Optional[Any] = Field(default=None, description="""The value associated with the key.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SlotDerivation', 'KeyVal']} })


class MappingSet(ConfiguredBaseModel):
    """
    Experimental. A mapping table read from an SSSOM/TSV file. Each mapping relates a subject to an object, and a slot derivation that names the set in mapped_by turns a source value matching a subject into its object.
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'from_schema': 'https://w3id.org/linkml/transformer'})

    name: str = Field(default=..., description="""The name slot derivations refer to the mapping set by.""", json_schema_extra = { "linkml_meta": {'domain_of': ['SchemaReference',
                       'ElementDerivation',
                       'ClassDefault',
                       'ObjectDerivation',
                       'SlotDerivation',
                       'EnumDerivation',
                       'PermissibleValueDerivation',
                       'MappingSet',
                       'Agent']} })
    path: str = Field(default=..., description="""Path to the SSSOM/TSV file, with its metadata block embedded. A relative path is resolved against the directory of the specification file that declares the mapping set.""", json_schema_extra = { "linkml_meta": {'domain_of': ['MappingSet']} })
    predicates: Optional[list[str]] = Field(default_factory=list, description="""The mapping predicates to accept, as CURIEs, in order of preference. Defaults to skos:exactMatch only. They are stated in the direction of use, from the source value to the target value, whether or not the set is inverted. When a source value has mappings under several of them, only those under the most preferred are used.""", json_schema_extra = { "linkml_meta": {'domain_of': ['MappingSet']} })
    invert: Optional[bool] = Field(default=None, description="""Read the file in reverse: a source value matches a mapping's object and yields its subject. A predicate is replaced by its inverse, so a skos:narrowMatch in the file is used as a skos:broadMatch.""", json_schema_extra = { "linkml_meta": {'domain_of': ['MappingSet']} })
    source_prefix: Optional[str] = Field(default=None, description="""A CURIE prefix added to a source value before it is looked up, for source data that holds bare codes such as 410.9 where the file has ICD9CM:410.9.""", json_schema_extra = { "linkml_meta": {'domain_of': ['MappingSet']} })
    target_prefix: Optional[str] = Field(default=None, description="""A CURIE prefix removed from a mapped value, for a target that holds bare codes.""", json_schema_extra = { "linkml_meta": {'domain_of': ['MappingSet']} })


class Agent(ConfiguredBaseModel):
    """
    An entity that can create or contribute to a digital object, such as an author or creator.
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'abstract': True, 'from_schema': 'https://w3id.org/linkml/transformer'})

    id: str = Field(default=..., description="""Identifier for the agent""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification', 'Agent']} })
    name: Optional[str] = Field(default=None, description="""Name of the agent""", json_schema_extra = { "linkml_meta": {'domain_of': ['SchemaReference',
                       'ElementDerivation',
                       'ClassDefault',
                       'ObjectDerivation',
                       'SlotDerivation',
                       'EnumDerivation',
                       'PermissibleValueDerivation',
                       'MappingSet',
                       'Agent'],
         'slot_uri': 'schema:name'} })
    type: Literal["Agent"] = Field(default="Agent", description="""Type of the agent""", json_schema_extra = { "linkml_meta": {'designates_type': True, 'domain_of': ['Agent']} })


class Person(Agent):
    """
    An individual person who contributes to a mapping specification
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'from_schema': 'https://w3id.org/linkml/transformer'})

    orcid: Optional[str] = Field(default=None, description="""ORCID identifier for the person""", json_schema_extra = { "linkml_meta": {'domain_of': ['Person']} })
    affiliation: Optional[str] = Field(default=None, description="""Institutional affiliation of the person""", json_schema_extra = { "linkml_meta": {'domain_of': ['Person']} })
    id: str = Field(default=..., description="""Identifier for the agent""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification', 'Agent']} })
    name: Optional[str] = Field(default=None, description="""Name of the agent""", json_schema_extra = { "linkml_meta": {'domain_of': ['SchemaReference',
                       'ElementDerivation',
                       'ClassDefault',
                       'ObjectDerivation',
                       'SlotDerivation',
                       'EnumDerivation',
                       'PermissibleValueDerivation',
                       'MappingSet',
                       'Agent'],
         'slot_uri': 'schema:name'} })
    type: Literal["Person"] = Field(default="Person", description="""Type of the agent""", json_schema_extra = { "linkml_meta": {'designates_type': True, 'domain_of': ['Agent']} })


class Organization(Agent):
    """
    An organization or institution that contributes to a mapping specification
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'from_schema': 'https://w3id.org/linkml/transformer'})

    ror_id: Optional[str] = Field(default=None, description="""ROR (Research Organization Registry) identifier""", json_schema_extra = { "linkml_meta": {'domain_of': ['Organization']} })
    url: Optional[str] = Field(default=None, description="""URL or web address of the organization""", json_schema_extra = { "linkml_meta": {'domain_of': ['Organization']} })
    id: str = Field(default=..., description="""Identifier for the agent""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification', 'Agent']} })
    name: Optional[str] = Field(default=None, description="""Name of the agent""", json_schema_extra = { "linkml_meta": {'domain_of': ['SchemaReference',
                       'ElementDerivation',
                       'ClassDefault',
                       'ObjectDerivation',
                       'SlotDerivation',
                       'EnumDerivation',
                       'PermissibleValueDerivation',
                       'MappingSet',
                       'Agent'],
         'slot_uri': 'schema:name'} })
    type: Literal["Organization"] = Field(default="Organization", description="""Type of the agent""", json_schema_extra = { "linkml_meta": {'designates_type': True, 'domain_of': ['Agent']} })


class Software(Agent):
    """
    A software tool or system used in creating mappings
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'from_schema': 'https://w3id.org/linkml/transformer'})

    version: Optional[str] = Field(default=None, description="""Version of the software""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification', 'SchemaReference', 'Software']} })
    repository_url: Optional[str] = Field(default=None, description="""URL to a code repository""", json_schema_extra = { "linkml_meta": {'domain_of': ['Software']} })
    id: str = Field(default=..., description="""Identifier for the agent""", json_schema_extra = { "linkml_meta": {'domain_of': ['TransformationSpecification', 'Agent']} })
    name: Optional[str] = Field(default=None, description="""Name of the agent""", json_schema_extra = { "linkml_meta": {'domain_of': ['SchemaReference',
                       'ElementDerivation',
                       'ClassDefault',
                       'ObjectDerivation',
                       'SlotDerivation',
                       'EnumDerivation',
                       'PermissibleValueDerivation',
                       'MappingSet',
                       'Agent'],
         'slot_uri': 'schema:name'} })
    type: Literal["Software"] = Field(default="Software", description="""Type of the agent""", json_schema_extra = { "linkml_meta": {'designates_type': True, 'domain_of': ['Agent']} })


class CopyDirective(ConfiguredBaseModel):
    """
    Instructs a Schema Mapper in how to map to a target schema. Not used for data transformation.
    This is the process to process a directive: 1. If `copy_all`, add all sub-elements to the list of sub-elements to be copied. 2. If `exclude`, remove the specified sub-elements from the above list. 3. If `exclude_all`, clean-up the above list. Effectively making previous steps useless. 4. If `include`, add the specified sub-elements from the list result of previous steps.
    Implementations might decide to somehow report (error, warning,...) meaningless combinations (like specifying `copy_all` and `exclude_all`).
    Validation on the correctness of the resulting derived schema might be done optionally by the implementation. For example, removing a slot but keeping a class that requires it would invalidate the derived-schema. It is always possible to validate the schema with the LinkML linter after derivation.
    What are the considered sub-elements depends on the calls of Element to be transformed. For example, for a class they are `slots` and `attributes`.
    """
    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'from_schema': 'https://w3id.org/linkml/transformer', 'status': 'testing'})

    element_name: str = Field(default=..., description="""Name of the source element this directive applies to (a class, slot, enum, etc.).""", json_schema_extra = { "linkml_meta": {'domain_of': ['CopyDirective']} })
    copy_all: Optional[bool] = Field(default=None, description="""Copy all sub-elements of the Element being derived.""", json_schema_extra = { "linkml_meta": {'domain_of': ['CopyDirective']} })
    exclude_all: Optional[bool] = Field(default=None, description="""Do not copy any of the sub-elements of the Element being derived.""", json_schema_extra = { "linkml_meta": {'domain_of': ['CopyDirective']} })
    exclude: Optional[Any] = Field(default=None, description="""Remove certain sub-elements from the list of sub-elements to be copied.
As of now there it is under-specified, how to specify the sub-elements to exclude. One possible implementation would be a list where all element types can be mixed, since there might not be name conflicts across element types.""", json_schema_extra = { "linkml_meta": {'domain_of': ['CopyDirective']} })
    include: Optional[Any] = Field(default=None, description="""Add certain sub-elements to the list of sub-elements to be copied.
As of now there it is under-specified, how to specify the sub-elements to include. One possible implementation would be a list where all element types can be mixed, since there might not be name conflicts across element types.""", json_schema_extra = { "linkml_meta": {'domain_of': ['CopyDirective']} })
    add: Optional[Any] = Field(default=None, description="""Add new sub-elements that are not present in the source element. Currently under-specified and not yet implemented (see issue #245).""", json_schema_extra = { "linkml_meta": {'domain_of': ['CopyDirective']} })


# Model rebuild
# see https://pydantic-docs.helpmanual.io/usage/models/#rebuilding-a-model
SpecificationComponent.model_rebuild()
TransformationSpecification.model_rebuild()
SchemaReference.model_rebuild()
ElementDerivation.model_rebuild()
ClassDefault.model_rebuild()
ClassDerivation.model_rebuild()
ObjectDerivation.model_rebuild()
AliasedClass.model_rebuild()
SlotDerivation.model_rebuild()
EnumDerivation.model_rebuild()
PermissibleValueDerivation.model_rebuild()
PrefixDerivation.model_rebuild()
UnitConversionConfiguration.model_rebuild()
Offset.model_rebuild()
StringificationConfiguration.model_rebuild()
Inverse.model_rebuild()
TransformationOperation.model_rebuild()
AggregationOperation.model_rebuild()
GroupingOperation.model_rebuild()
PivotOperation.model_rebuild()
KeyVal.model_rebuild()
MappingSet.model_rebuild()
Agent.model_rebuild()
Person.model_rebuild()
Organization.model_rebuild()
Software.model_rebuild()
CopyDirective.model_rebuild()
