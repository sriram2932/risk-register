"""A risk register for a construction project.

A risk is scored on two scales, likelihood and impact, each from 1 to 5.
The score is likelihood times impact, and the score puts the risk in a band:

- 1 to 4: Low
- 5 to 9: Medium
- 10 to 16: High
- 17 to 25: Extreme

The register itself is a JSON file, so it can live in version control next to
the programme and the BOQ. The CLI adds risks, lists them, draws the 5 by 5
risk matrix, and writes a Markdown report.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field

CATEGORIES = (
    "Safety",
    "Programme",
    "Cost",
    "Quality",
    "Environment",
    "Commercial",
    "Design",
    "Procurement",
    "Other",
)

STATUSES = ("open", "mitigating", "closed")

BANDS = (
    (17, 25, "Extreme"),
    (10, 16, "High"),
    (5, 9, "Medium"),
    (1, 4, "Low"),
)

BAND_ORDER = ("Extreme", "High", "Medium", "Low")


def band_for_score(score: int) -> str:
    """Return the band name for a score from 1 to 25."""
    for low, high, name in BANDS:
        if low <= score <= high:
            return name
    raise ValueError(f"score {score} is outside 1 to 25")


def validate_rating(name: str, value: int) -> int:
    """Check a likelihood or impact rating is an integer from 1 to 5."""
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValueError(f"{name} must be a whole number from 1 to 5, got {value!r}")
    if value < 1 or value > 5:
        raise ValueError(f"{name} must be from 1 to 5, got {value}")
    return value


@dataclass
class Risk:
    """One risk on the register."""

    id: str
    title: str
    category: str
    likelihood: int
    impact: int
    owner: str = "Unassigned"
    description: str = ""
    mitigation: str = ""
    status: str = "open"
    residual_likelihood: int | None = None
    residual_impact: int | None = None
    date_raised: str = ""
    review_date: str = ""

    def __post_init__(self) -> None:
        validate_rating("likelihood", self.likelihood)
        validate_rating("impact", self.impact)
        if self.residual_likelihood is not None:
            validate_rating("residual likelihood", self.residual_likelihood)
        if self.residual_impact is not None:
            validate_rating("residual impact", self.residual_impact)
        if self.category not in CATEGORIES:
            raise ValueError(
                f"category must be one of {', '.join(CATEGORIES)}, got {self.category!r}"
            )
        if self.status not in STATUSES:
            raise ValueError(
                f"status must be one of {', '.join(STATUSES)}, got {self.status!r}"
            )
        if not self.title.strip():
            raise ValueError("title must not be blank")

    @property
    def score(self) -> int:
        return self.likelihood * self.impact

    @property
    def band(self) -> str:
        return band_for_score(self.score)

    @property
    def residual_score(self) -> int | None:
        if self.residual_likelihood is None or self.residual_impact is None:
            return None
        return self.residual_likelihood * self.residual_impact

    @property
    def residual_band(self) -> str | None:
        score = self.residual_score
        if score is None:
            return None
        return band_for_score(score)

    @property
    def is_active(self) -> bool:
        return self.status != "closed"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "category": self.category,
            "description": self.description,
            "likelihood": self.likelihood,
            "impact": self.impact,
            "score": self.score,
            "band": self.band,
            "owner": self.owner,
            "mitigation": self.mitigation,
            "status": self.status,
            "residual_likelihood": self.residual_likelihood,
            "residual_impact": self.residual_impact,
            "residual_score": self.residual_score,
            "residual_band": self.residual_band,
            "date_raised": self.date_raised,
            "review_date": self.review_date,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Risk":
        return cls(
            id=data["id"],
            title=data["title"],
            category=data["category"],
            likelihood=data["likelihood"],
            impact=data["impact"],
            owner=data.get("owner", "Unassigned"),
            description=data.get("description", ""),
            mitigation=data.get("mitigation", ""),
            status=data.get("status", "open"),
            residual_likelihood=data.get("residual_likelihood"),
            residual_impact=data.get("residual_impact"),
            date_raised=data.get("date_raised", ""),
            review_date=data.get("review_date", ""),
        )


def sort_by_score(risks: list[Risk]) -> list[Risk]:
    """Sort worst first: highest score, then highest impact, then by id."""
    return sorted(risks, key=lambda r: (-r.score, -r.impact, r.id))


def count_by_band(risks: list[Risk]) -> dict[str, int]:
    """Count risks in each band, including bands with zero risks."""
    counts = {band: 0 for band in BAND_ORDER}
    for risk in risks:
        counts[risk.band] += 1
    return counts


def count_by_category(risks: list[Risk]) -> dict[str, int]:
    """Count risks in each category, leaving out categories with none."""
    counts: dict[str, int] = {}
    for risk in risks:
        counts[risk.category] = counts.get(risk.category, 0) + 1
    return dict(sorted(counts.items(), key=lambda item: (-item[1], item[0])))


def top_risks(risks: list[Risk], n: int = 5) -> list[Risk]:
    """Return the n worst active risks, worst first."""
    active = [r for r in risks if r.is_active]
    return sort_by_score(active)[:n]
