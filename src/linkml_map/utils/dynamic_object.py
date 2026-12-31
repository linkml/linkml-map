"""Generate an object from a dict."""

from typing import Any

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


def _expand_simple_dict_entry(value: Any, sv: SchemaView, rng: str) -> Any:
    """Expand a SimpleDict entry ``key: scalar`` into ``{slot: scalar}``.

    In a compact dict collection, an entry may be given as a scalar when the
    range class has exactly one non-key slot. That scalar is the value of the
    non-key slot.

    :param value: Entry value from the dict.
    :param sv: SchemaView of the schema that describes the data.
    :param rng: Range class name of the collection slot.
    :return: The expanded entry, or *value* unchanged if it is not a SimpleDict entry.
    """
    if isinstance(value, (dict, list)) or rng not in sv.all_classes():
        return value
    key_slot = sv.get_identifier_slot(rng, use_key=True)
    if key_slot is None:
        return value
    non_key = [s for s in sv.class_induced_slots(rng) if s.name != key_slot.name]
    if len(non_key) == 1 and not non_key[0].multivalued:
        return {non_key[0].name: value}
    return value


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
    attrs = {}
    for k, v in obj.items():
        slot = sv.induced_slot(k, target)
        rng = slot.range
        if slot.multivalued:
            if isinstance(v, list):
                v = [dynamic_object(x, sv, rng) for x in v]
            if isinstance(v, dict):
                id_slot = sv.get_identifier_slot(slot.range, use_key=True)
                mapped = {}
                for xk, x in v.items():
                    x = dynamic_object(_expand_simple_dict_entry(x, sv, rng), sv, rng)
                    if id_slot is not None and isinstance(x, DynObj):
                        setattr(x, id_slot.name, xk)
                    mapped[xk] = x
                v = mapped
        else:
            v = dynamic_object(v, sv, rng)
        attrs[k] = v
    cls = type(camelcase(target), (DynObj,), {})
    return cls(**attrs)
