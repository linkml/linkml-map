---
search:
  boost: 5.0
---

# Slot: mapped_by 


_Experimental. The name of a mapping set that maps the source value to the target value, or a list of them applied in order, each to the result of the one before. Applied when value_mappings and expression_mappings have no entry for the value. A value with no mapping is unmapped: it takes value_if_unmapped, or comes out null._



<div data-search-exclude markdown="1">



URI: [linkmlmap:slot/mapped_by](https://w3id.org/linkml/transformer/slot/mapped_by)
<!-- no inheritance hierarchy -->





## Applicable Classes

| Name | Description | Modifies Slot |
| --- | --- | --- |
| [SlotDerivation](../classes/SlotDerivation.md) | A specification of how to derive the value of a target slot from a source slo... |  no  |






## Properties

### Type and Range

| Property | Value |
| --- | --- |
| Range | [String](../types/String.md) |
| Domain Of | [SlotDerivation](../classes/SlotDerivation.md) |
### Cardinality and Requirements

| Property | Value |
| --- | --- |
| Multivalued | Yes |


### Slot Characteristics

| Property | Value |
| --- | --- |
| Owner | [SlotDerivation](../classes/SlotDerivation.md) |












## Identifier and Mapping Information





### Schema Source


* from schema: https://w3id.org/linkml/transformer




## Mappings

| Mapping Type | Mapped Value |
| ---  | ---  |
| self | linkmlmap:mapped_by |
| native | linkmlmap:mapped_by |




## LinkML Source

<details>
```yaml
name: mapped_by
description: 'Experimental. The name of a mapping set that maps the source value to
  the target value, or a list of them applied in order, each to the result of the
  one before. Applied when value_mappings and expression_mappings have no entry for
  the value. A value with no mapping is unmapped: it takes value_if_unmapped, or comes
  out null.'
from_schema: https://w3id.org/linkml/transformer
rank: 1000
owner: SlotDerivation
domain_of:
- SlotDerivation
range: string
multivalued: true

```
</details></div>