"""Tests for the JSON store: load, save, ids and error cases."""

import json

import pytest

from risk_register.model import Risk
from risk_register.store import (
    RegisterError,
    find_risk,
    load_register,
    next_id,
    save_register,
)


def test_next_id_first_free_number(sample_risks):
    assert next_id(sample_risks) == "R-06"
    assert next_id([]) == "R-01"


def test_next_id_fills_gaps():
    risks = [Risk(id="R-01", title="A", category="Cost", likelihood=1, impact=1),
             Risk(id="R-03", title="B", category="Cost", likelihood=1, impact=1)]
    assert next_id(risks) == "R-02"


def test_save_and_load_round_trip(register_path, sample_risks):
    data = load_register(register_path)
    assert data["project"] == "Test project"
    assert len(data["risks"]) == len(sample_risks)
    assert data["risks"][0].title == "Flood"
    assert data["risks"][0].score == 20


def test_load_missing_file_raises(tmp_path):
    with pytest.raises(RegisterError):
        load_register(tmp_path / "nope.json")


def test_load_invalid_json_raises(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("{not json", encoding="utf-8")
    with pytest.raises(RegisterError):
        load_register(path)


def test_load_without_risks_list_raises(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text(json.dumps({"project": "x"}), encoding="utf-8")
    with pytest.raises(RegisterError):
        load_register(path)


def test_load_duplicate_ids_raises(tmp_path):
    path = tmp_path / "dup.json"
    risk = {"id": "R-01", "title": "A", "category": "Cost",
            "likelihood": 1, "impact": 1}
    path.write_text(json.dumps({"project": "x", "risks": [risk, risk]}),
                    encoding="utf-8")
    with pytest.raises(RegisterError):
        load_register(path)


def test_load_bad_risk_entry_raises(tmp_path):
    path = tmp_path / "bad.json"
    risk = {"id": "R-01", "title": "A", "category": "Cost",
            "likelihood": 9, "impact": 1}
    path.write_text(json.dumps({"project": "x", "risks": [risk]}),
                    encoding="utf-8")
    with pytest.raises(RegisterError):
        load_register(path)


def test_find_risk_returns_match(sample_risks):
    assert find_risk(sample_risks, "R-03").title == "Noise complaint"


def test_find_risk_unknown_id_raises(sample_risks):
    with pytest.raises(RegisterError):
        find_risk(sample_risks, "R-99")


def test_save_sorts_by_id(tmp_path, sample_risks):
    path = tmp_path / "out.json"
    save_register(path, "P", list(reversed(sample_risks)))
    ids = [r["id"] for r in json.loads(path.read_text())["risks"]]
    assert ids == sorted(ids)
