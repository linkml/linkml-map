"""Generate an object from a dict."""

from typing import Any

from linkml.generators.common.type_designators import get_accepted_type_designator_values
from linkml_runtime import SchemaView
from linkml_runtime.utils.formatutils import camelcase


class DynObj:
    def __init__(self, **kwargs) -> None:
        for k, v in kwargs.items():
            setattr(self, k, v)

    def __str__(self) -> str:
        return str(vars(self))

    def __getattr__(self, p: str) -> Any:
        return vars(self).get(p, None)


def designated_class(obj: dict, sv: SchemaView, class_name: str) -> str:
    """
    Return the class an object says it is, given the class its slot expects.

    A slot whose range is a parent class can hold an object of a subclass, which the object
    names in the slot that has ``designates_type``.

    :param obj: The object as a dict.
    :param sv: Schema that describes the object.
    :param class_name: Class expected at this place in the data.
    :return: The named class if it is *class_name* or one of its descendants, otherwise *class_name*.
    """
    if class_name not in sv.all_classes():
        return class_name
    designator = sv.get_type_designator_slot(class_name)
    value = obj.get(designator.name) if designator else None
    if value is None:
        return class_name
    for descendant in sv.class_descendants(class_name):
        if str(value) in get_accepted_type_designator_values(sv, designator, sv.get_class(descendant)):
            return descendant
    return class_name


def dynamic_object(obj: dict, sv: SchemaView, target: str):
    """
    Generate a dynamic object from a dict.

    :param obj:
    :param sv:
    :param target:
    :return:
    """
    if target in sv.all_enums():
        return obj
    if target in sv.all_types():
        return obj
    if not isinstance(obj, dict):
        return obj
    target = designated_class(obj, sv, target)
    attrs = {}
    for k, v in obj.items():
        slot = sv.induced_slot(k, target)
        rng = slot.range
        if slot.multivalued:
            if isinstance(v, list):
                v = [dynamic_object(x, sv, rng) for x in v]
            if isinstance(v, dict):
                v = {xk: dynamic_object(x, sv, rng) for xk, x in v.items()}
                id_slot = sv.get_identifier_slot(slot.range, use_key=True)
                if id_slot is not None:
                    for k1, v1 in v.items():
                        setattr(v1, id_slot.name, k1)
        else:
            v = dynamic_object(v, sv, rng)
        attrs[k] = v
    cls = type(camelcase(target), (DynObj,), {})
    return cls(**attrs)
