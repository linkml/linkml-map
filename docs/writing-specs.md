# Writing Specifications

## Typing Output to the Target Schema

Given a target schema (`--target-schema`, or `target_schemaview` from Python), each value is
converted to the target slot's range before it is written. This applies whether the value
comes from `populated_from`, `expr:` or `value:`.

With this target schema:

```yaml
classes:
  Person:
    attributes:
      id:
        identifier: true
      sex:
        range: SexEnum
      weight_kg:
        range: decimal
      smoker:
        range: boolean
enums:
  SexEnum:
    permissible_values:
      FEMALE:
        meaning: OMOP:8532
        aliases: [female, F]
      MALE:
        meaning: OMOP:8507
        aliases: [male, M]
```

a spec that only renames columns:

```yaml
class_derivations:
  Person:
    populated_from: Row
    slot_derivations:
      id:
      sex:
      weight_kg:
        populated_from: weight
      smoker:
```

turns this TSV, where every value is a string:

```
id  sex        weight  smoker
P1  female     70.50   false
P2  OMOP:8507  81      true
P3  unknown    65.2    false
```

into:

```json
{"id": "P1", "sex": "FEMALE", "weight_kg": 70.50, "smoker": false}
{"id": "P2", "sex": "MALE", "weight_kg": 81, "smoker": true}
{"id": "P3", "sex": "unknown", "weight_kg": 65.2, "smoker": false}
```

with the warning `'unknown' is not a permissible value of enum SexEnum`.

**Datatypes.** Values are converted when the target range is `integer`, `float`, `decimal`,
`boolean` or `string`, or a type derived from one of them. Other types, such as dates and
URIs, pass through as they are. A value that
can't be parsed, such as `no` for a boolean, fails the row at mapping time rather than
producing output that fails validation later. `decimal` values are kept exact, trailing
zeros included, in every output format.

**Enums.** A value is matched against the enum's permissible values by key, then `meaning`
(CURIEs are expanded, so `OMOP:8507` matches its full URI), then `title`, then `aliases`,
and written as the permissible value's key. The first of those that matches decides; a
value matching two permissible values the same way is an error, as is a value matching
none. Without `--strict` both are warnings and the value passes through unchanged; with
it, the row fails. Enums defined by a query (`reachable_from`, `matches`, `concepts`,
`include`, `minus`, `inherits`) or with no permissible values aren't resolved.

**Overriding the target.** A `range:` on a slot derivation takes precedence over the target
schema. `validate-spec` warns when that override means values won't be coerced or resolved
to the target slot's range, such as `range: string` on an enum slot.

## Joining Tables

When the source is a directory of tables, a class derivation can read slots from a second
table. Name the table and the columns that link it:

```yaml
class_derivations:
  Observation:
    populated_from: Visit
    joins:
      Participant:
        source_key: participant      # column in Visit
        lookup_key: participant_id   # column in Participant
    slot_derivations:
      id:
        populated_from: visit_id
      weight:
        populated_from: weight_kg
      sex:
        populated_from: Participant.sex
      born:
        expr: "{Participant.birth_year}"
```

Use `join_on: <column>` instead when both tables name the key column the same. If they do,
the `joins:` block can be left out entirely: a reference like `{Participant.sex}` is joined
on the column the two tables share.

```bash
linkml-map map-data -T spec.yaml -s source.yaml --source-type Visit -f jsonl data/
```

with `data/Visit.tsv` and `data/Participant.tsv` gives:

```json
{"id": "V1", "weight": 70.5, "sex": "F", "born": 1980}
{"id": "V2", "weight": 81, "sex": "M", "born": 1975}
{"id": "V3", "weight": 65}
```

A row with no match in the joined table, like `V3`, gets no values from it.

## Filtering Rows

A class derivation maps every row of its table. When it applies to only some rows — one
exam of a table that holds several, say — give it `filter_rows`, an expression that must be
true for the row to produce a record:

```yaml
class_derivations:
  Visit:
    populated_from: exams
    filter_rows: "{exam} == 1"
    slot_derivations:
      id:
        expr: "{pid} + ':exam1'"
      label:
        value: EXAM 1
```

A row that fails the filter yields nothing. Without it, every other row would
still yield a `Visit` labelled `EXAM 1`, and an `expr` like
`case(({exam} == 1, ...), (True, None))` only leaves those records without an id.

An empty cell is None in the filter, the same as in any expression. An ordering comparison
on it (`{exam} >= 1`) comes out None and rejects the row, but `==` and `!=` compare it like
any other value, so `{exam} != 2` keeps rows where `exam` is empty. To drop them, guard for
None: `{exam} is not None and {exam} != 2`.

If a filter keeps none of the rows it saw, `map-data` logs a warning when the run ends. That
can be right, as on a file holding a subset of a study, so it never fails the run, even
under `--strict`.

A filter can read joined tables like any expression (`{people.cohort} == "original"`).
On a nested class derivation it decides whether the row contributes that object: a
rejected row adds nothing to a multivalued slot and leaves a single-valued one empty.

## Mapping Values with SSSOM Files

!!! warning "Experimental"
    Mapping sets cover the core of the SSSOM standard and may change as they meet real files.

A slot's `value_mappings` holds a mapping table in the spec. When the table is a published
or shared mapping between two vocabularies, keep it as an
[SSSOM](https://mapping-commons.github.io/sssom/) file and name it in the spec instead.
Declare the file once under `mapping_sets`, then point a slot at it with `mapped_by`:

```yaml
mapping_sets:
  icd9_to_icd10:
    path: mappings/icd9-icd10.sssom.tsv

class_derivations:
  Death:
    populated_from: deaths
    slot_derivations:
      cause:
        populated_from: code
        mapped_by: icd9_to_icd10
        value_if_unmapped: ICD10:R99
```

A source value that matches a mapping's `subject_id` comes out as its `object_id`. A value
with no mapping is unmapped, as with `value_mappings`: it takes `value_if_unmapped`, or
comes out null. If the slot also has `value_mappings`, they are tried first, so a slot can
override the file for a few values.

The file is SSSOM/TSV with its metadata block embedded. A relative `path` is resolved
against the directory of the spec file that declares the mapping set, so the mapping files
can live beside the specs. A mapping whose `predicate_modifier` is `Not`, or whose object is
`sssom:NoTermFound`, is not a mapping.

A mapping set takes these options:

| Option | Meaning |
|---|---|
| `predicates` | The predicates to accept, in order of preference. Defaults to `skos:exactMatch` only. When a value has mappings under several, only those under the first it has are used. |
| `invert` | Read the file the other way, from `object_id` to `subject_id`. |
| `source_prefix` | A prefix added to the source value before the lookup, for data that holds `410.9` where the file has `ICD9CM:410.9`. |
| `target_prefix` | A prefix removed from the mapped value, for a target that holds bare codes. |

```yaml
mapping_sets:
  icd10_to_icd9:
    path: mappings/icd9-icd10.sssom.tsv
    invert: true
    predicates: [skos:exactMatch, skos:broadMatch]
    target_prefix: ICD9CM
```

`predicates` are stated in the direction the set is used, from source value to target
value. Accepting `skos:broadMatch` means a value may map to a broader one, whether or not
the set is inverted: on an inverted set, a `skos:narrowMatch` in the file is what counts as
a broad match.

When a value has more than one mapping, a multivalued target slot gets all of them. A
single-valued slot can't hold them, so the row is an error. `validate-spec` warns about a
mapping set that can do this to a single-valued slot.

`mapped_by` also takes a list of mapping sets, applied in order, each to the result of the
one before:

```yaml
cause_group:
  populated_from: code
  mapped_by: [icd9_to_icd10, icd10_to_group]
```

A value that has no mapping at any step is unmapped.

When a run ends, `map-data` logs how many values each `mapped_by` left unmapped, and the
most frequent of them.

## Working with Auto-Generated Schemas

When working with schemas auto-generated from tabular data (e.g., via [schema-automator](https://github.com/linkml/schema-automator)),
foreign key relationships may not be defined. The `source_schema_patches` feature allows you to augment the source schema
with additional type information needed for cross-table lookups.

### Cross-Class Slot Lookups

Use dot notation in `populated_from` to traverse foreign key relationships:

```yaml
class_derivations:
  FlatPerson:
    populated_from: Person
    slot_derivations:
      id:
      name:
      org_name:
        populated_from: org_id.name  # Get 'name' from the Organization referenced by org_id
```

This requires:
1. The source schema defines `org_id` with `range: Organization`
2. The referenced objects are indexed. `map-data` indexes its YAML or JSON input for you; from
   Python, call `transformer.index(container_data, "Container")` before mapping. For tables,
   use [joins](#joining-tables) instead.

### Inlined Nested Data

The same dot notation also traverses *inlined* nested objects (tree-shaped sources such
as XML, JSON Schema, OWL, or EML), walking directly into the nested structure:

```yaml
class_derivations:
  SchemaDefinition:
    populated_from: EMLDocument
    slot_derivations:
      title:
        populated_from: dataset.title  # 'title' inside the inlined 'dataset' object
```

A segment is treated as inline traversal when the source slot is declared `inlined` /
`inlined_as_list`, or when the value is a nested object at runtime. No `ObjectIndex` is
needed — the nested data is already present. Mapping each item of a multivalued inline
list through a sibling class derivation is not yet supported
([#265](https://github.com/linkml/linkml-map/issues/265)); such a path raises an error
naming the multivalued segment.

### Schema Patches for Auto-Generated Schemas

If your source schema doesn't define FK relationships (common with auto-generated schemas),
use `source_schema_patches` to add them:

```yaml
source_schema_patches:
  classes:
    Person:
      attributes:
        org_id:
          range: Organization  # Add FK relationship

class_derivations:
  FlatPerson:
    populated_from: Person
    slot_derivations:
      org_name:
        populated_from: org_id.name  # Now works with the patched schema
```

The patches use standard LinkML schema YAML structure and are applied before transformation runs.
This keeps your auto-generated schemas reproducible while adding semantic information discovered during transform design.

## Identifiers

When the target schema gives a class an identifier slot (`identifier: true`), every record
of that class needs a value for it. A class derivation provides one in one of two ways:

- **Derive it** like any other slot. Use this when other records refer to the id — a
  natural key that a referring spec can recompute, e.g.
  `uuid5("https://example.org/Visit", str({participant}) + ":" + str({visit}))`.
- **Mint it** with `mint_ids: true`. The id becomes a UUID5 hash of the record's own
  content. Use this for records nothing refers to.

If a derivation does neither, linkml-map refuses to produce output and names the class
derivation. With `--continue-on-error`, it reports the problem once, writes the records
without ids, and exits non-zero. Without a target schema there is no identifier to check.

### Turning minting on

Minting is off unless asked for. It can be turned on, or off again, at three levels;
the most specific setting wins:

```yaml
mint_ids: false              # 1. the whole specification (also the default)

class_defaults:              # 2. every derivation of a target class
  MeasurementObservation: {mint_ids: true}
  Quantity: {mint_ids: true}

class_derivations:
  MeasurementObservation:
    populated_from: lab_results
    mint_ids: false          # 3. this derivation only
    slot_derivations:
      ...
```

Abstract and mixin target classes are skipped, since they have no records of their own.
An `id` derived by an ancestor derivation (`is_a`) counts as derived.

When specifications are merged from several files, `mint_ids` and `class_defaults` must
agree across them: conflicting values are an error rather than being decided by file
order. A single file per directory holding these settings applies to everything merged
with it.

### What a minted id is

```
id = uuid5(uuid5(NAMESPACE_URL, "<target schema id>/<TargetClass>"), canonical(record))
```

The record is hashed as emitted — after derivation, without hidden slots or the id itself.
Its canonical form sorts keys; drops nulls, empty lists, and empty objects; sorts list
items unless the target slot is `list_elements_ordered`; writes every number in one
fixed-point form (so `5`, `5.0`, and `5.00` agree, and floats are rounded to 15
significant digits first); and includes nested objects with their own minted ids.

The same record always gets the same id, whatever the row order, chunking, or parallelism,
and identical records get identical ids, so duplicates are easy to find. But these are
**content hashes, not stable identifiers**: changing any emitted value — or adding a slot
that has a value — changes the id. Don't mint ids for classes other records refer to; give
those `mint_ids: false` so a forgotten derivation is caught. The background is in
[#342](https://github.com/linkml/linkml-map/issues/342).
