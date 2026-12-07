"""Load and save the risk register, a JSON file with one list of risks."""

from __future__ import annotations

import json
from pathlib import Path

from .model import Risk

SCHEMA_VERSION = 1


class RegisterError(ValueError):
    """Raised when a register file cannot be read or a risk id is wrong."""


def next_id(risks: list[Risk]) -> str:
    """Return the next free id, R-01, R-02, and so on."""
    used = set()
    for risk in risks:
        if risk.id.startswith("R-") and risk.id[2:].isdigit():
            used.add(int(risk.id[2:]))
    number = 1
    while number in used:
        number += 1
    return f"R-{number:02d}"


def load_register(path: str | Path) -> dict:
    """Load a register file and return {"project": str, "risks": [Risk]}."""
    path = Path(path)
    if not path.exists():
        raise RegisterError(f"register file not found: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise RegisterError(f"register file is not valid JSON: {path}: {exc}") from exc
    if not isinstance(data, dict) or "risks" not in data:
        raise RegisterError(f"register file has no 'risks' list: {path}")
    risks = []
    for item in data["risks"]:
        try:
            risks.append(Risk.from_dict(item))
        except (KeyError, ValueError, TypeError) as exc:
            raise RegisterError(f"bad risk entry in {path}: {exc}") from exc
    ids = [risk.id for risk in risks]
    if len(ids) != len(set(ids)):
        raise RegisterError(f"register file has duplicate risk ids: {path}")
    return {"project": data.get("project", ""), "risks": risks}


def save_register(path: str | Path, project: str, risks: list[Risk]) -> None:
    """Write the register to a JSON file, risks sorted by id."""
    path = Path(path)
    data = {
        "schema_version": SCHEMA_VERSION,
        "project": project,
        "risks": [risk.to_dict() for risk in sorted(risks, key=lambda r: r.id)],
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def find_risk(risks: list[Risk], risk_id: str) -> Risk:
    """Return the risk with this id, or raise RegisterError."""
    for risk in risks:
        if risk.id == risk_id:
            return risk
    raise RegisterError(f"no risk with id {risk_id}")
