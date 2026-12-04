"""Invert a transformation specification."""

import logging
import re
from copy import copy
from dataclasses import dataclass, field

from linkml_runtime import SchemaView

from linkml_map.datamodel.transformer_model import (
    ClassDerivation,
    CollectionType,
    EnumDerivation,
    MappingSet,
    PermissibleValueDerivation,
    SlotDerivation,
    TransformationSpecification,
    UnitConversionConfiguration,
)
from linkml_map.utils.mapping_set import DEFAULT_PREDICATES, INVERSE_PREDICATES

logger = logging.getLogger(__name__)


class NonInvertibleSpecificationError(ValueError):
    """Error thrown when a specification is not invertible."""


@dataclass
class TransformationSpecificationInverter:
    """
    Invert a transformation specification.
    """

    source_schemaview: SchemaView = None
    """The source schema for the forward transformation.
    Note this becomes the target schema for the generated inverse transformation,
    because the goal of the inverted transformation is to map back to the original source."""

    target_schemaview: SchemaView = None
    """The target schema for the forward transformation.
    Note this becomes the source schema for the generated inverse transformation."""

    strict: bool = field(default=True)

    def invert(self, spec: TransformationSpecification) -> TransformationSpecification:
        """
        Invert a transformation specification.

        :param spec:
        :return:
        """
        logger.info("Inverting specification")
        inverted_spec = TransformationSpecification()
        for cd in spec.class_derivations:
            inverted_cd = self.invert_class_derivation(cd, spec)
            inverted_spec.class_derivations.append(inverted_cd)
        for ed in spec.enum_derivations.values():
            inverted_ed = self.invert_enum_derivation(ed, spec)
            inverted_spec.enum_derivations[inverted_ed.name] = inverted_ed
        for ms in (spec.mapping_sets or {}).values():
            inverted_spec.mapping_sets[ms.name] = self.invert_mapping_set(ms)
        return inverted_spec

    def invert_mapping_set(self, ms: MappingSet) -> MappingSet:
        """
        Invert a mapping set, so it maps target values back to source values.

        The file is read the other way, each accepted predicate becomes its inverse,
        and the source and target prefixes swap.

        :param ms:
        :return:
        """
        predicates = ms.predicates or list(DEFAULT_PREDICATES)
        unknown = [p for p in predicates if p not in INVERSE_PREDICATES]
        if unknown:
            msg = f"Cannot invert mapping set {ms.name}: {', '.join(unknown)} has no known inverse"
            raise NonInvertibleSpecificationError(msg)
        return MappingSet(
            name=ms.name,
            path=ms.path,
            predicates=[INVERSE_PREDICATES[p] for p in predicates],
            invert=not ms.invert,
            source_prefix=ms.target_prefix,
            target_prefix=ms.source_prefix,
        )

    def invert_class_derivation(self, cd: ClassDerivation, spec: TransformationSpecification) -> ClassDerivation:
        """
        Invert a class derivation.

        :param cd:
        :param spec:
        :return:
        """
        inverted_cd = ClassDerivation(name=cd.populated_from if cd.populated_from else cd.name, populated_from=cd.name)
        for sd in cd.slot_derivations.values():
            if sd.hide:
                # Hidden slots have no target counterpart, so they have nothing
                # to invert from.
                continue
            inverted_sd = self.invert_slot_derivation(sd, cd, spec)
            if inverted_sd:
                inverted_cd.slot_derivations[inverted_sd.name] = inverted_sd
            elif self.strict:
                msg = f"Cannot invert slot derivation: {sd.name}"
                raise NonInvertibleSpecificationError(msg)
        return inverted_cd

    def invert_enum_derivation(self, ed: EnumDerivation, spec: TransformationSpecification) -> EnumDerivation:
        """
        Invert an enum derivation.

        :param ed:
        :param spec:
        :return:
        """
        inverted_ed = EnumDerivation(name=ed.populated_from if ed.populated_from else ed.name, populated_from=ed.name)
        if inverted_ed.expr:
            msg = "TODO: invert enum derivation with expression"
            raise NonInvertibleSpecificationError(msg)
        for pv_deriv in ed.permissible_value_derivations.values():
            sources = pv_deriv.populated_from or [pv_deriv.name]
            if len(sources) > 1:
                msg = (
                    f"Cannot invert PermissibleValueDerivation '{pv_deriv.name}': "
                    f"populated_from has multiple source values {sources}, "
                    f"which is not a one-to-one mapping."
                )
                raise NonInvertibleSpecificationError(msg)
            inverted_name = sources[0]
            inverted_pv_deriv = PermissibleValueDerivation(
                name=inverted_name,
                populated_from=[pv_deriv.name],
            )
            inverted_ed.permissible_value_derivations[inverted_pv_deriv.name] = inverted_pv_deriv
        return inverted_ed

    def invert_slot_derivation(
        self, sd: SlotDerivation, cd: ClassDerivation, spec: TransformationSpecification
    ) -> SlotDerivation | None:
        """
        Invert a slot derivation.

        :param sd:
        :param cd:
        :param spec:
        :return:
        """
        populated_from = sd.populated_from
        if sd.expr:
            if re.match(r"^\w+$", sd.expr):
                populated_from = sd.expr
            else:
                if not self.strict:
                    return None
                # TODO: add logic for reversible expressions
                msg = f"Cannot invert expression {sd.expr} in slot derivation: {sd.name}"
                raise NonInvertibleSpecificationError(msg)

        if not populated_from:
            # use defaults. TODO: decide on semantics of defaults
            populated_from = sd.name
        inverted_sd = SlotDerivation(name=populated_from, populated_from=sd.name)
        if sd.mapped_by:
            inverted_sd.mapped_by = list(reversed(sd.mapped_by))
        source_cls_name = cd.populated_from
        if (source_cls_name is None or source_cls_name in self.source_schemaview.all_classes()) and sd.populated_from:
            source_slot = self.source_schemaview.induced_slot(sd.populated_from, source_cls_name)
        else:
            source_slot = None
        if sd.range:
            inverted_sd.range = source_slot.range
            if source_slot.range in self.source_schemaview.all_classes():
                id_slot = self.source_schemaview.get_identifier_slot(source_slot.range, use_key=True)
                if id_slot:
                    inverted_sd.dictionary_key = id_slot.name
        if source_slot and source_slot.multivalued:
            if source_slot.inlined_as_list:
                inverted_sd.cast_collection_as = CollectionType.MultiValuedList
            elif source_slot.inlined and source_slot.range in self.source_schemaview.all_classes():
                id_slot = self.source_schemaview.get_identifier_slot(source_slot.range, use_key=True)
                if id_slot:
                    inverted_sd.cast_collection_as = CollectionType.MultiValuedDict
                    inverted_sd.dictionary_key = id_slot.name
        if sd.unit_conversion:
            source_slot = self.source_schemaview.induced_slot(sd.populated_from, source_cls_name)
            target_unit = None
            target_unit_scheme = None
            if source_slot.unit is not None:
                for p in ["ucum_code", "symbol"]:
                    target_unit = getattr(source_slot.unit, p, None)
                    if target_unit is not None:
                        target_unit_scheme = p
                        break
            inverted_uc = UnitConversionConfiguration(target_unit=target_unit, target_unit_scheme=target_unit_scheme)
            if sd.unit_conversion.source_unit_slot:
                inverted_uc.target_unit_slot = sd.unit_conversion.source_unit_slot
            if sd.unit_conversion.source_magnitude_slot:
                inverted_uc.target_magnitude_slot = sd.unit_conversion.source_magnitude_slot
            if sd.unit_conversion.target_unit:
                inverted_uc.source_unit = sd.unit_conversion.target_unit
            inverted_sd.unit_conversion = inverted_uc
        if sd.stringification:
            inverted_sd.stringification = copy(sd.stringification)
            inverted_sd.stringification.reversed = not inverted_sd.stringification.reversed
        return inverted_sd
