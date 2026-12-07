"""Plain text and Markdown reports for the register."""

from __future__ import annotations

from .matrix import matrix_markdown, matrix_text
from .model import Risk, count_by_band, count_by_category, sort_by_score, top_risks


def list_text(risks: list[Risk]) -> str:
    """One line per risk: id, score, band, title, owner, status."""
    lines = []
    for risk in sort_by_score(risks):
        residual = ""
        if risk.residual_score is not None:
            residual = f" (residual {risk.residual_score}, {risk.residual_band})"
        lines.append(
            f"{risk.id}  {risk.score:2d} {risk.band:<7} {risk.title} "
            f"[{risk.category}, {risk.owner}, {risk.status}]{residual}"
        )
    return "\n".join(lines) + "\n"


def report_markdown(project: str, risks: list[Risk]) -> str:
    """A full Markdown report: summary, matrix, top risks, full register."""
    active = [r for r in risks if r.is_active]
    closed = [r for r in risks if not r.is_active]
    bands = count_by_band(active)
    categories = count_by_category(active)
    lines = []
    lines.append(f"# Risk report: {project}")
    lines.append("")
    lines.append(
        f"{len(active)} active risks and {len(closed)} closed, "
        f"out of {len(risks)} on the register."
    )
    lines.append("")
    lines.append("## Summary by band")
    lines.append("")
    lines.append("| Band | Score range | Active risks |")
    lines.append("| --- | --- | --- |")
    for band, (low, high) in (
        ("Extreme", (17, 25)),
        ("High", (10, 16)),
        ("Medium", (5, 9)),
        ("Low", (1, 4)),
    ):
        lines.append(f"| {band} | {low} to {high} | {bands[band]} |")
    lines.append("")
    lines.append("## Summary by category")
    lines.append("")
    lines.append("| Category | Active risks |")
    lines.append("| --- | --- |")
    for category, count in categories.items():
        lines.append(f"| {category} | {count} |")
    lines.append("")
    lines.append("## Risk matrix")
    lines.append("")
    lines.append(matrix_markdown(risks))
    lines.append("")
    lines.append("L low, M medium, H high, E extreme. The number in brackets is the")
    lines.append("count of active risks in that cell. Closed risks are not counted.")
    lines.append("")
    lines.append("## Top risks")
    lines.append("")
    for risk in top_risks(risks, 5):
        lines.append(f"### {risk.id}: {risk.title} ({risk.score}, {risk.band})")
        lines.append("")
        lines.append(f"- Category: {risk.category}")
        lines.append(f"- Likelihood {risk.likelihood}, impact {risk.impact}")
        lines.append(f"- Owner: {risk.owner}")
        lines.append(f"- Status: {risk.status}")
        if risk.description:
            lines.append(f"- What it is: {risk.description}")
        if risk.mitigation:
            lines.append(f"- Mitigation: {risk.mitigation}")
        if risk.residual_score is not None:
            lines.append(
                f"- Residual risk: {risk.residual_score} ({risk.residual_band}) "
                f"after mitigation"
            )
        if risk.review_date:
            lines.append(f"- Review by: {risk.review_date}")
        lines.append("")
    lines.append("## Full register")
    lines.append("")
    lines.append(
        "| ID | Risk | Category | L | I | Score | Band | Owner | Status | Residual |"
    )
    lines.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for risk in sort_by_score(risks):
        residual = (
            f"{risk.residual_score} ({risk.residual_band})"
            if risk.residual_score is not None
            else "-"
        )
        lines.append(
            f"| {risk.id} | {risk.title} | {risk.category} | {risk.likelihood} | "
            f"{risk.impact} | {risk.score} | {risk.band} | {risk.owner} | "
            f"{risk.status} | {residual} |"
        )
    lines.append("")
    return "\n".join(lines)


def report_text(project: str, risks: list[Risk]) -> str:
    """A plain text version of the report, for the terminal."""
    active = [r for r in risks if r.is_active]
    lines = []
    lines.append(f"Risk report: {project}")
    lines.append(f"{len(active)} active risks, {len(risks) - len(active)} closed")
    lines.append("")
    lines.append(matrix_text(risks))
    lines.append("Top risks")
    lines.append("---------")
    for risk in top_risks(risks, 5):
        lines.append(f"{risk.id}  {risk.score:2d} {risk.band:<7} {risk.title}")
    lines.append("")
    lines.append("Full register")
    lines.append("-------------")
    lines.append(list_text(risks))
    return "\n".join(lines)
