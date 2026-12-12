"""Stable, lossless metric specification identity generation."""
from __future__ import annotations

import hashlib
import json
from enum import Enum
from typing import Any


IDENTITY_FORMAT_VERSION = 1

_ROLE_FIELDS: dict[str, tuple[str, ...]] = {
    "primary": ("metric_type", "campaign_id", "objective", "success_event", "metric_definition_key"),
    "secondary_constraint": ("metric_type", "campaign_id", "secondary_metric", "metric_definition_key"),
    "diagnostic": ("metric_type", "campaign_id", "diagnostic_source", "metric_definition_key"),
    "financial_parameter": (
        "metric_type", "campaign_id", "parameter_scope", "case_id", "parameter_id", "parameter_kind",
        "target", "unit_basis", "effective_from", "effective_to",
    ),
    "experiment_endpoint": (
        "metric_type", "campaign_id", "endpoint_metric_spec_id", "comparison_id", "arm_id",
        "metric_definition_key",
    ),
}


def _plain(value: Any) -> Any:
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, dict):
        return {str(k): _plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    return value


def metric_identity(payload: dict[str, Any]) -> dict[str, Any]:
    """Return the role-specific identity document hashed into an ID.

    Canonical JSON preserves field boundaries and avoids ambiguous concatenation
    (for example, `ab` + `c` versus `a` + `bc`). Registry versions are recorded
    on specs but are not identity fields; semantic spec changes use a new
    `specification_version` and registry release.
    """
    role = _plain(payload.get("metric_role"))
    if role not in _ROLE_FIELDS:
        raise ValueError(f"Unsupported metric role for ID generation: {role!r}")
    fields = _ROLE_FIELDS[role]
    missing = [name for name in fields if name not in payload]
    if missing:
        raise ValueError(f"Missing identity fields for role {role!r}: {', '.join(missing)}")
    identity = {name: _plain(payload[name]) for name in fields}
    identity["metric_role"] = role
    identity["specification_version"] = _plain(payload.get("specification_version", "1.0.0"))
    return {"identity_format_version": IDENTITY_FORMAT_VERSION, "identity": identity}


def generate_metric_spec_id(payload: dict[str, Any]) -> str:
    """Generate a deterministic SHA-256 ID from canonical structured identity."""
    document = metric_identity(payload)
    canonical = json.dumps(document, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    role = document["identity"]["metric_role"]
    return f"ms-{role}-{digest}"
