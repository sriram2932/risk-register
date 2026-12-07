"""Tests for the text and Markdown reports."""

from risk_register.report import list_text, report_markdown, report_text


def test_list_text_worst_first(sample_risks):
    text = list_text(sample_risks)
    lines = text.splitlines()
    assert lines[0].startswith("R-01  20 Extreme")
    assert lines[1].startswith("R-02  16 High")
    assert lines[2].startswith("R-05   9 Medium")
    assert lines[-1].startswith("R-04   2 Low")
    assert "residual 10, High" in lines[0]


def test_report_markdown_sections(sample_risks):
    md = report_markdown("Test project", sample_risks)
    assert "# Risk report: Test project" in md
    assert "4 active risks and 1 closed, out of 5 on the register." in md
    assert "| Extreme | 17 to 25 | 1 |" in md
    assert "| High | 10 to 16 | 1 |" in md
    assert "## Risk matrix" in md
    assert "## Top risks" in md
    assert "### R-01: Flood (20, Extreme)" in md
    assert "## Full register" in md
    assert "| R-01 | Flood | Environment | 4 | 5 | 20 | Extreme |" in md
    assert "| R-05 | Old permit issue | Safety | 3 | 3 | 9 | Medium |" in md


def test_report_markdown_residual_shown(sample_risks):
    md = report_markdown("Test project", sample_risks)
    assert "Residual risk: 10 (High) after mitigation" in md


def test_report_text_contains_matrix_and_top(sample_risks):
    text = report_text("Test project", sample_risks)
    assert "Risk report: Test project" in text
    assert "4 active risks, 1 closed" in text
    assert "Risk matrix" in text
    assert "Top risks" in text
    assert "Full register" in text


def test_report_markdown_empty_register():
    md = report_markdown("Empty", [])
    assert "0 active risks and 0 closed, out of 0 on the register." in md
    assert "| Extreme | 17 to 25 | 0 |" in md
