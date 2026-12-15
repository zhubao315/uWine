"""Alias-based entity resolution.

Unresolved names are never guessed: they go to a pending queue for
human review, per data-governance policy.
"""
from __future__ import annotations


class Resolver:
    def __init__(self, alias_map=None) -> None:
        self.alias_map = {k.lower(): v for k, v in (alias_map or {}).items()}

    def resolve_name(self, name):
        if not name:
            return None
        return self.alias_map.get(str(name).strip().lower())

    def resolve_record(self, record):
        out = dict(record)
        pending = []
        for name_key, id_key in (
            ("wine_name", "wine_id"),
            ("winery_name", "winery_id"),
            ("region_name", "region_id"),
        ):
            if out.get(id_key):
                continue
            resolved = self.resolve_name(out.get(name_key))
            if resolved:
                out[id_key] = resolved
            elif out.get(name_key):
                pending.append(f"{name_key}:{out[name_key]}")
        return out, pending
