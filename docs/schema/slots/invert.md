---
search:
  boost: 5.0
---

# Slot: invert 


_Read the file in reverse: a source value matches a mapping's object and yields its subject. A predicate is replaced by its inverse, so a skos:narrowMatch in the file is used as a skos:broadMatch._



<div data-search-exclude markdown="1">



URI: [linkmlmap:slot/invert](https://w3id.org/linkml/transformer/slot/invert)
<!-- no inheritance hierarchy -->





## Applicable Classes

| Name | Description | Modifies Slot |
| --- | --- | --- |
| [MappingSet](../classes/MappingSet.md) | Experimental |  no  |






## Properties

### Type and Range

| Property | Value |
| --- | --- |
| Range | [Boolean](../types/Boolean.md) |
| Domain Of | [MappingSet](../classes/MappingSet.md) |
### Slot Characteristics

| Property | Value |
| --- | --- |
| Owner | [MappingSet](../classes/MappingSet.md) |












## Identifier and Mapping Information





### Schema Source


* from schema: https://w3id.org/linkml/transformer




## Mappings

| Mapping Type | Mapped Value |
| ---  | ---  |
| self | linkmlmap:invert |
| native | linkmlmap:invert |




## LinkML Source

<details>
```yaml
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

```
</details></div>