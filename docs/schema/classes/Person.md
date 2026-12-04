---
search:
  boost: 10.0
---

# Class: Person 


_An individual person who contributes to a mapping specification_



<div data-search-exclude markdown="1">



URI: [linkmlmap:class/Person](https://w3id.org/linkml/transformer/class/Person)





```mermaid
 classDiagram
    class Person
    click Person href "../../classes/Person/"
      Agent <|-- Person
        click Agent href "../../classes/Agent/"
      
      Person : affiliation
        
      Person : id
        
      Person : name
        
      Person : orcid
        
      Person : type
        
      
```





## Inheritance
* [Agent](../classes/Agent.md)
    * **Person**


## Slots

| Name | Cardinality and Range | Description | Inheritance |
| ---  | --- | --- | --- |
| [orcid](../slots/orcid.md) | 0..1 <br/> [Uriorcurie](../types/Uriorcurie.md) | ORCID identifier for the person | direct |
| [affiliation](../slots/affiliation.md) | 0..1 <br/> [String](../types/String.md) | Institutional affiliation of the person | direct |
| [id](../slots/id.md) | 1 <br/> [Uriorcurie](../types/Uriorcurie.md) | Identifier for the agent | [Agent](../classes/Agent.md) |
| [name](../slots/name.md) | 0..1 <br/> [String](../types/String.md) | Name of the agent | [Agent](../classes/Agent.md) |
| [type](../slots/type.md) | 0..1 <br/> [String](../types/String.md) | Type of the agent | [Agent](../classes/Agent.md) |















## Identifier and Mapping Information





### Schema Source


* from schema: https://w3id.org/linkml/transformer




## Mappings

| Mapping Type | Mapped Value |
| ---  | ---  |
| self | linkmlmap:Person |
| native | linkmlmap:Person |






## LinkML Source

<!-- TODO: investigate https://stackoverflow.com/questions/37606292/how-to-create-tabbed-code-blocks-in-mkdocs-or-sphinx -->

### Direct

<details>
```yaml
name: Person
description: An individual person who contributes to a mapping specification
from_schema: https://w3id.org/linkml/transformer
is_a: Agent
attributes:
  orcid:
    name: orcid
    description: ORCID identifier for the person
    from_schema: https://w3id.org/linkml/transformer
    rank: 1000
    domain_of:
    - Person
    range: uriorcurie
  affiliation:
    name: affiliation
    description: Institutional affiliation of the person
    from_schema: https://w3id.org/linkml/transformer
    rank: 1000
    domain_of:
    - Person
    range: string

```
</details>

### Induced

<details>
```yaml
name: Person
description: An individual person who contributes to a mapping specification
from_schema: https://w3id.org/linkml/transformer
is_a: Agent
attributes:
  orcid:
    name: orcid
    description: ORCID identifier for the person
    from_schema: https://w3id.org/linkml/transformer
    rank: 1000
    owner: Person
    domain_of:
    - Person
    range: uriorcurie
  affiliation:
    name: affiliation
    description: Institutional affiliation of the person
    from_schema: https://w3id.org/linkml/transformer
    rank: 1000
    owner: Person
    domain_of:
    - Person
    range: string
  id:
    name: id
    description: Identifier for the agent
    from_schema: https://w3id.org/linkml/transformer
    identifier: true
    owner: Person
    domain_of:
    - TransformationSpecification
    - Agent
    range: uriorcurie
    required: true
  name:
    name: name
    description: Name of the agent
    from_schema: https://w3id.org/linkml/transformer
    slot_uri: schema:name
    owner: Person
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
    range: string
  type:
    name: type
    description: Type of the agent
    from_schema: https://w3id.org/linkml/transformer
    rank: 1000
    designates_type: true
    owner: Person
    domain_of:
    - Agent
    range: string

```
</details></div>