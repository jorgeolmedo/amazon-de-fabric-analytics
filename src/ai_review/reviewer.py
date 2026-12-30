from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ReviewFinding:
    severity: str  # "PASS" | "WARN" | "BLOCK"
    rule: str
    message: str


def review_kpi_note(sql_or_note: str) -> list[ReviewFinding]:
    text = sql_or_note.lower()
    findings: list[ReviewFinding] = []

    if "tacos" in text and "/" in text and "nullif" not in text:
        findings.append(
            ReviewFinding(
                severity="BLOCK",
                rule="safe_division",
                message="TACOS division lacks NULLIF guard against zero net sales.",
            )
        )

    if "contribution_margin" in text and "ad_spend" not in text:
        findings.append(
            ReviewFinding(
                severity="WARN",
                rule="unit_economics_completeness",
                message="Contribution margin discussion omits ad_spend_eur; verify if intentional.",
            )
        )

    if "days_of_cover" in text and "snapshot" not in text and "latest" not in text:
        findings.append(
            ReviewFinding(
                severity="WARN",
                rule="point_in_time_grain",
                message="Days-of-cover note should state the inventory snapshot date.",
            )
        )

    if not findings:
        findings.append(
            ReviewFinding(
                severity="PASS",
                rule="baseline_checks",
                message="No obvious metric or grain issues detected.",
            )
        )

    return findings