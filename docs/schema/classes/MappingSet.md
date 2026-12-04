---
search:
  boost: 10.0
---

# Class: MappingSet 


_Experimental. A mapping table read from an SSSOM/TSV file. Each mapping relates a subject to an object, and a slot derivation that names the set in mapped_by turns a source value matching a subject into its object._



<div data-search-exclude markdown="1">



URI: [linkmlmap:class/MappingSet](https://w3id.org/linkml/transformer/class/MappingSet)





```mermaid
 classDiagram
    class MappingSet
    click MappingSet href "../../classes/MappingSet/"
      MappingSet : invert
        
      MappingSet : name
        
      MappingSet : path
        
      MappingSet : predicates
        
      MappingSet : source_prefix
        
      MappingSet : target_prefix
        
      
```




<!-- no inheritance hierarchy -->

## Slots

| Name | Cardinality and Range | Description | Inheritance |
| ---  | --- | --- | --- |
| [name](../slots/name.md) | 1 <br/> [String](../types/String.md) | The name slot derivations refer to the mapping set by | direct |
| [path](../slots/path.md) | 1 <br/> [String](../types/String.md) | Path to the SSSOM/TSV file, with its metadata block embedded | direct |
| [predicates](../slots/predicates.md) | * <br/> [String](../types/String.md) | The mapping predicates to accept, as CURIEs, in order of preference | direct |
| [invert](../slots/invert.md) | 0..1 <br/> [Boolean](../types/Boolean.md) | Read the file in reverse: a source value matches a mapping's object and yield... | direct |
| [source_prefix](../slots/source_prefix.md) | 0..1 <br/> [String](../types/String.md) | A CURIE prefix added to a source value before it is looked up, for source dat... | direct |
| [target_prefix](../slots/target_prefix.md) | 0..1 <br/> [String](../types/String.md) | A CURIE prefix removed from a mapped value, for a target that holds bare code... | direct |





## Usages

| used by | used in | type | used |
| ---  | --- | --- | --- |
| [TransformationSpecification](../classes/TransformationSpecification.md) | [mapping_sets](../slots/mapping_sets.md) | range | [MappingSet](../classes/MappingSet.md) |












## Identifier and Mapping Information





### Schema Source


* from schema: https://w3id.org/linkml/transformer




## Mappings

| Mapping Type | Mapped Value |
| ---  | ---  |
| self | linkmlmap:MappingSet |
| native | linkmlmap:MappingSet |






## LinkML Source

<!-- TODO: investigate https://stackoverflow.com/questions/37606292/how-to-create-tabbed-code-blocks-in-mkdocs-or-sphinx -->

### Direct

<details>
```yaml
name: MappingSet
description: Experimental. A mapping table read from an SSSOM/TSV file. Each mapping
  relates a subject to an object, and a slot derivation that names the set in mapped_by
  turns a source value matching a subject into its object.
from_schema: https://w3id.org/linkml/transformer
attributes:
  name:
    name: name
    description: The name slot derivations refer to the mapping set by.
    from_schema: https://w3id.org/linkml/transformer
    key: true
    domain_of:
    - SchemaReference
    - ElementDerivation
    - ClassDefault
    - ObjectDerivation
    - SlotDerivation
    - EnumDerivation
    - PermissibleValueDerivation
    - MappingSet
    - Agent
  path:
    name: path
    description: Path to the SSSOM/TSV file, with its metadata block embedded. A relative
      path is resolved against the directory of the specification file that declares
      the mapping set.
    from_schema: https://w3id.org/linkml/transformer
    rank: 1000
    domain_of:
    - MappingSet
    required: true
  predicates:
    name: predicates
    description: The mapping predicates to accept, as CURIEs, in order of preference.
      Defaults to skos:exactMatch only. They are stated in the direction of use, from
      the source value to the target value, whether or not the set is inverted. When
      a source value has mappings under several of them, only those under the most
      preferred are used.
    from_schema: https://w3id.org/linkml/transformer
    rank: 1000
    domain_of:
    - MappingSet
    range: string
    multivalued: true
  invert:
    name: invert
    description: 'Read the file in reverse: a source value matches a mapping''s object
      and yields its subject. A predicate is replaced by its inverse, so a skos:narrowMatch
      in the file is used as a skos:broadMatch.'
    from_schema: https://w3id.org/linkml/transformer
    rank: 1000
    domain_of:
    - MappingSet
    range: boolean
  source_prefix:
    name: source_prefix
    description: A CURIE prefix added to a source value before it is looked up, for
      source data that holds bare codes such as 410.9 where the file has ICD9CM:410.9.
    from_schema: https://w3id.org/linkml/transformer
    rank: 1000
    domain_of:
    - MappingSet
  target_prefix:
    name: target_prefix
    description: A CURIE prefix removed from a mapped value, for a target that holds
      bare codes.
    from_schema: https://w3id.org/linkml/transformer
    rank: 1000
    domain_of:
    - MappingSet

```
</details>

### Induced

<details>
```yaml
name: MappingSet
description: Experimental. A mapping table read from an SSSOM/TSV file. Each mapping
  relates a subject to an object, and a slot derivation that names the set in mapped_by
  turns a source value matching a subject into its object.
from_schema: https://w3id.org/linkml/transformer
attributes:
  name:
    name: name
    description: The name slot derivations refer to the mapping set by.
    from_schema: https://w3id.org/linkml/transformer
    key: true
    owner: MappingSet
    domain_of:
    - SchemaReference
    - ElementDerivation
    - ClassDefault
    - ObjectDerivation
    - SlotDerivation
    - EnumDerivation
    - PermissibleValueDerivation
    - MappingSet
    - Agent
    required: true
  path:
    name: path
    description: Path to the SSSOM/TSV file, with its metadata block embedded. A relative
      path is resolved against the directory of the specification file that declares
      the mapping set.
    from_schema: https://w3id.org/linkml/transformer
    rank: 1000
    owner: MappingSet
    domain_of:
    - MappingSet
    required: true
  predicates:
    name: predicates
    description: The mapping predicates to accept, as CURIEs, in order of preference.
      Defaults to skos:exactMatch only. They are stated in the direction of use, from
      the source value to the target value, whether or not the set is inverted. When
      a source value has mappings under several of them, only those under the most
      preferred are used.
    from_schema: https://w3id.org/linkml/transformer
    rank: 1000
    owner: MappingSet
    domain_of:
    - MappingSet
    range: string
    multivalued: true
  invert:
    name: invert
    description: 'Read the file in reverse: a source value matches a mapping''s object
      and yields its subject. A predicate is replaced by its inverse, so a skos:narrowMatch
      in the file is used as a skos:broadMatch.'
    from_schema: https://w3id.org/linkml/transformer
    rank: 1000
    owner: MappingSet
    domain_of:
    - MappingSet
    range: boolean
  source_prefix:
    name: source_prefix
    description: A CURIE prefix added to a source value before it is looked up, for
      source data that holds bare codes such as 410.9 where the file has ICD9CM:410.9.
    from_schema: https://w3id.org/linkml/transformer
    rank: 1000
    owner: MappingSet
    domain_of:
    - MappingSet
  target_prefix:
    name: target_prefix
    description: A CURIE prefix removed from a mapped value, for a target that holds
      bare codes.
    from_schema: https://w3id.org/linkml/transformer
    rank: 1000
    owner: MappingSet
    domain_of:
    - MappingSet

```
</details></div>