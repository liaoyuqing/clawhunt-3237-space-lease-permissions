"""Deterministic identifiers for fictional demo data."""

import uuid


def stable_id(kind: str, name: str) -> str:
    """Return a stable UUID string for a fictional demo entity."""
    key = f"spacelease.demo/{kind}/{name}"
    return str(uuid.uuid5(uuid.NAMESPACE_URL, key))
