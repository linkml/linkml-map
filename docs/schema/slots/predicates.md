---
search:
  boost: 5.0
---

# Slot: predicates 


_The mapping predicates to accept, as CURIEs, in order of preference. Defaults to skos:exactMatch only. They are stated in the direction of use, from the source value to the target value, whether or not the set is inverted. When a source value has mappings under several of them, only those under the most preferred are used._



<div data-search-exclude markdown="1">



URI: [linkmlmap:slot/predicates](https://w3id.org/linkml/transformer/slot/predicates)
<!-- no inheritance hierarchy -->





## Applicable Classes

| Name | Description | Modifies Slot |
| --- | --- | --- |
| [MappingSet](../classes/MappingSet.md) | Experimental |  no  |






## Properties

### Type and Range

| Property | Value |
| --- | --- |
| Range | [String](../types/String.md) |
| Domain Of | [MappingSet](../classes/MappingSet.md) |
### Cardinality and Requirements

| Property | Value |
| --- | --- |
| Multivalued | Yes |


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
| self | linkmlmap:predicates |
| native | linkmlmap:predicates |




## LinkML Source

<details>
```yaml
name: predicates
description: The mapping predicates to accept, as CURIEs, in order of preference.
  Defaults to skos:exactMatch only. They are stated in the direction of use, from
  the source value to the target value, whether or not the set is inverted. When a
  source value has mappings under several of them, only those under the most preferred
  are used.
from_schema: https://w3id.org/linkml/transformer
rank: 1000
owner: MappingSet
domain_of:
- MappingSet
range: string
multivalued: true

```
</details></div>