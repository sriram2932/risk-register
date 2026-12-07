"""Shared fixtures for the risk register tests."""

from __future__ import annotations

import pytest

from risk_register.model import Risk


@pytest.fixture
def sample_risks() -> list[Risk]:
    return [
        Risk(id="R-01", title="Flood", category="Environment",
             likelihood=4, impact=5, owner="Site Manager", status="mitigating",
             residual_likelihood=2, residual_impact=5),
        Risk(id="R-02", title="Late panels", category="Programme",
             likelihood=4, impact=4, owner="Procurement Lead", status="open"),
        Risk(id="R-03", title="Noise complaint", category="Environment",
             likelihood=3, impact=2, owner="Site Manager", status="open"),
        Risk(id="R-04", title="Damaged boards", category="Quality",
             likelihood=2, impact=1, owner="Site Manager", status="open"),
        Risk(id="R-05", title="Old permit issue", category="Safety",
             likelihood=3, impact=3, owner="Safety Officer", status="closed"),
    ]


@pytest.fixture
def register_path(tmp_path, sample_risks):
    from risk_register.store import save_register

    path = tmp_path / "register.json"
    save_register(path, "Test project", sample_risks)
    return path
