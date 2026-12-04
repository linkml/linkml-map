---
search:
  boost: 5.0
---

# Slot: mapping_sets 


_Experimental. Named mapping tables read from SSSOM/TSV files, which a slot derivation uses through mapped_by._



<div data-search-exclude markdown="1">



URI: [linkmlmap:slot/mapping_sets](https://w3id.org/linkml/transformer/slot/mapping_sets)
<!-- no inheritance hierarchy -->





## Applicable Classes

| Name | Description | Modifies Slot |
| --- | --- | --- |
| [TransformationSpecification](../classes/TransformationSpecification.md) | A collection of mappings between source and target classes |  no  |






## Properties

### Type and Range

| Property | Value |
| --- | --- |
| Range | [MappingSet](../classes/MappingSet.md) |
| Domain Of | [TransformationSpecification](../classes/TransformationSpecification.md) |
### Cardinality and Requirements

| Property | Value |
| --- | --- |
| Multivalued | Yes |


### Slot Characteristics

| Property | Value |
| --- | --- |
| Owner | [TransformationSpecification](../classes/TransformationSpecification.md) |












## Identifier and Mapping Information





### Schema Source


* from schema: https://w3id.org/linkml/transformer




## Mappings

| Mapping Type | Mapped Value |
| ---  | ---  |
| self | linkmlmap:mapping_sets |
| native | linkmlmap:mapping_sets |




## LinkML Source

<details>
```yaml
name: mapping_sets
description: Experimental. Named mapping tables read from SSSOM/TSV files, which a
  slot derivation uses through mapped_by.
from_schema: https://w3id.org/linkml/transformer
rank: 1000
owner: TransformationSpecification
domain_of:
- TransformationSpecification
range: MappingSet
multivalued: true
inlined: true

```
</details></div>