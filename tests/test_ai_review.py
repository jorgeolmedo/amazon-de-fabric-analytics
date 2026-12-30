from src.ai_review.reviewer import review_kpi_note


def test_reviewer_blocks_unsafe_tacos_division() -> None:
    findings = review_kpi_note("SELECT ad_spend_eur / net_sales_eur AS tacos")
    assert any(f.severity == "BLOCK" for f in findings)


def test_reviewer_passes_governed_note() -> None:
    findings = review_kpi_note(
        "Snapshot contribution_margin_eur includes ad_spend_eur and days_of_cover."
    )
    assert findings[0].severity == "PASS"