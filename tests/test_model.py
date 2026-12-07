"""Tests for scoring, bands, validation, sorting and counts."""

import pytest

from risk_register.model import (
    band_for_score,
    count_by_band,
    count_by_category,
    sort_by_score,
    top_risks,
    validate_rating,
)
from risk_register.model import Risk


def _risk(**kwargs):
    base = {"id": "R-01", "title": "Test risk", "category": "Cost",
            "likelihood": 3, "impact": 3}
    base.update(kwargs)
    return Risk(**base)


def test_score_is_likelihood_times_impact():
    assert _risk(likelihood=4, impact=5).score == 20


def test_band_boundaries():
    assert band_for_score(1) == "Low"
    assert band_for_score(4) == "Low"
    assert band_for_score(5) == "Medium"
    assert band_for_score(9) == "Medium"
    assert band_for_score(10) == "High"
    assert band_for_score(16) == "High"
    assert band_for_score(17) == "Extreme"
    assert band_for_score(25) == "Extreme"


def test_band_for_score_rejects_out_of_range():
    with pytest.raises(ValueError):
        band_for_score(0)
    with pytest.raises(ValueError):
        band_for_score(26)


def test_band_property_matches_score():
    assert _risk(likelihood=5, impact=5).band == "Extreme"
    assert _risk(likelihood=1, impact=1).band == "Low"


def test_residual_score_and_band():
    risk = _risk(likelihood=4, impact=5, residual_likelihood=2, residual_impact=3)
    assert risk.residual_score == 6
    assert risk.residual_band == "Medium"


def test_residual_score_is_none_without_both_ratings():
    risk = _risk(likelihood=4, impact=5, residual_likelihood=2)
    assert risk.residual_score is None
    assert risk.residual_band is None


def test_validate_rating_rejects_out_of_range():
    for bad in (0, 6, -1):
        with pytest.raises(ValueError):
            validate_rating("likelihood", bad)


def test_validate_rating_rejects_non_integer():
    for bad in (2.5, "3", True, None):
        with pytest.raises(ValueError):
            validate_rating("impact", bad)


def test_risk_rejects_bad_category():
    with pytest.raises(ValueError):
        _risk(category="Legal")


def test_risk_rejects_bad_status():
    with pytest.raises(ValueError):
        _risk(status="ignored")


def test_risk_rejects_blank_title():
    with pytest.raises(ValueError):
        _risk(title="   ")


def test_risk_rejects_bad_residual_rating():
    with pytest.raises(ValueError):
        _risk(residual_likelihood=6)


def test_is_active_false_only_when_closed(sample_risks):
    assert sample_risks[0].is_active is True
    assert sample_risks[4].is_active is False


def test_sort_by_score_worst_first_then_impact_then_id():
    risks = [
        _risk(id="R-03", likelihood=2, impact=5),
        _risk(id="R-01", likelihood=4, impact=4),
        _risk(id="R-02", likelihood=4, impact=4),
        _risk(id="R-04", likelihood=1, impact=1),
    ]
    ordered = [r.id for r in sort_by_score(risks)]
    assert ordered == ["R-01", "R-02", "R-03", "R-04"]


def test_count_by_band_includes_empty_bands(sample_risks):
    counts = count_by_band([r for r in sample_risks if r.is_active])
    assert counts == {"Extreme": 1, "High": 1, "Medium": 1, "Low": 1}


def test_count_by_category(sample_risks):
    counts = count_by_category([r for r in sample_risks if r.is_active])
    assert counts == {"Environment": 2, "Programme": 1, "Quality": 1}


def test_top_risks_excludes_closed_and_limits(sample_risks):
    top = top_risks(sample_risks, 2)
    assert [r.id for r in top] == ["R-01", "R-02"]
    assert all(r.is_active for r in top_risks(sample_risks, 10))


def test_to_dict_round_trip():
    risk = _risk(residual_likelihood=2, residual_impact=3, mitigation="Do it")
    restored = Risk.from_dict(risk.to_dict())
    assert restored == risk
    assert restored.score == risk.score
