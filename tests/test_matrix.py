"""Tests for the 5 by 5 risk matrix."""

from risk_register.matrix import matrix_counts, matrix_markdown, matrix_text
from risk_register.model import Risk


def _risk(risk_id, likelihood, impact, status="open"):
    return Risk(id=risk_id, title="T", category="Cost",
                likelihood=likelihood, impact=impact, status=status)


def test_matrix_counts_group_by_cell():
    risks = [_risk("R-01", 4, 5), _risk("R-02", 4, 5), _risk("R-03", 1, 1)]
    assert matrix_counts(risks) == {(4, 5): 2, (1, 1): 1}


def test_matrix_counts_excludes_closed():
    risks = [_risk("R-01", 4, 5), _risk("R-02", 4, 5, status="closed")]
    assert matrix_counts(risks) == {(4, 5): 1}


def test_matrix_text_shows_counts_and_bands(sample_risks):
    text = matrix_text(sample_risks)
    assert "E1" in text  # R-01 at likelihood 4, impact 5
    assert "H1" in text  # R-02 at likelihood 4, impact 4
    assert "Extreme: 1" in text
    assert "High: 1" in text
    assert "Medium: 1" in text
    assert "Low: 1" in text
    assert "Likelihood" in text
    assert "Impact" in text


def test_matrix_text_empty_register():
    text = matrix_text([])
    assert "Extreme: 0" in text
    assert "Low: 0" in text


def test_matrix_markdown_rows_top_down(sample_risks):
    md = matrix_markdown(sample_risks)
    lines = md.splitlines()
    assert lines[0].startswith("| Impact / Likelihood |")
    row_5 = [line for line in lines if line.startswith("| 5 |")][0]
    assert "E (1)" in row_5
    row_1 = [line for line in lines if line.startswith("| 1 |")][0]
    assert "L (1)" in row_1
