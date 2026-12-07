"""The 5 by 5 risk matrix: impact down the side, likelihood across the top.

Each cell holds the number of active risks with that likelihood and impact.
The letter in the cell is the band for that score: L low, M medium, H high,
E extreme. Closed risks are left out, because the matrix shows what is live.
"""

from __future__ import annotations

from .model import BAND_ORDER, Risk, band_for_score

BAND_LETTER = {"Low": "L", "Medium": "M", "High": "H", "Extreme": "E"}


def matrix_counts(risks: list[Risk]) -> dict[tuple[int, int], int]:
    """Count active risks per (likelihood, impact) cell."""
    counts: dict[tuple[int, int], int] = {}
    for risk in risks:
        if not risk.is_active:
            continue
        key = (risk.likelihood, risk.impact)
        counts[key] = counts.get(key, 0) + 1
    return counts


def matrix_text(risks: list[Risk]) -> str:
    """Draw the matrix as plain text, with a legend and a band summary."""
    counts = matrix_counts(risks)
    rows = []
    for impact in range(5, 0, -1):
        cells = " | ".join(_cell(counts, like, impact) for like in range(1, 6))
        rows.append(f"   {impact} | {cells} |")
    width = len(rows[0])
    lines = []
    lines.append("Risk matrix (active risks only)")
    lines.append("")
    lines.append("Impact ^")
    lines.extend(rows)
    lines.append("       " + "-" * (width - 7))
    lines.append("         1    2    3    4    5  -> Likelihood")
    lines.append("")
    lines.append("Each cell shows the band letter and the count of risks in it.")
    lines.append("L low, M medium, H high, E extreme. A blank cell has no risks.")
    active = [r for r in risks if r.is_active]
    for band in BAND_ORDER:
        in_band = [r for r in active if r.band == band]
        lines.append(f"{band}: {len(in_band)}")
    return "\n".join(lines) + "\n"


def _cell(counts: dict[tuple[int, int], int], likelihood: int, impact: int) -> str:
    """One matrix cell, 4 characters wide: band letter plus the count."""
    count = counts.get((likelihood, impact), 0)
    letter = BAND_LETTER[band_for_score(likelihood * impact)]
    if count == 0:
        return f" {letter}  "
    return f"{letter}{count:<3d}"


def matrix_markdown(risks: list[Risk]) -> str:
    """The same matrix as a Markdown table, impact 5 at the top."""
    counts = matrix_counts(risks)
    rows = ["| Impact / Likelihood | 1 | 2 | 3 | 4 | 5 |",
            "| --- | --- | --- | --- | --- | --- |"]
    for impact in range(5, 0, -1):
        cells = []
        for likelihood in range(1, 6):
            count = counts.get((likelihood, impact), 0)
            letter = BAND_LETTER[band_for_score(likelihood * impact)]
            cells.append(f"{letter} ({count})" if count else letter)
        rows.append(f"| {impact} | " + " | ".join(cells) + " |")
    return "\n".join(rows)
