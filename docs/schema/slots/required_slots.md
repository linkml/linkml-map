---
search:
  boost: 5.0
---

# Slot: required_slots 


_Slot derivations that must come out with a value for the object to be emitted. If any of them is None or an empty list once the slots are derived, the row yields no object: no record at the top level, and no nested object under a slot._



<div data-search-exclude markdown="1">



URI: [linkmlmap:slot/required_slots](https://w3id.org/linkml/transformer/slot/required_slots)
<!-- no inheritance hierarchy -->





## Applicable Classes

| Name | Description | Modifies Slot |
| --- | --- | --- |
| [ClassDerivation](../classes/ClassDerivation.md) | A specification of how to derive a target class from a source class |  no  |






## Properties

### Type and Range

| Property | Value |
| --- | --- |
| Range | [String](../types/String.md) |
| Domain Of | [ClassDerivation](../classes/ClassDerivation.md) |
### Cardinality and Requirements

| Property | Value |
| --- | --- |
| Multivalued | Yes |


### Slot Characteristics

| Property | Value |
| --- | --- |
| Owner | [ClassDerivation](../classes/ClassDerivation.md) |












## Identifier and Mapping Information





### Schema Source


* from schema: https://w3id.org/linkml/transformer




## Mappings

| Mapping Type | Mapped Value |
| ---  | ---  |
| self | linkmlmap:required_slots |
| native | linkmlmap:required_slots |




## LinkML Source

<details>
```yaml
name: required_slots
description: 'Slot derivations that must come out with a value for the object to be
  emitted. If any of them is None or an empty list once the slots are derived, the
  row yields no object: no record at the top level, and no nested object under a slot.'
from_schema: https://w3id.org/linkml/transformer
rank: 1000
owner: ClassDerivation
domain_of:
- ClassDerivation
range: string
multivalued: true

```
</details></div>