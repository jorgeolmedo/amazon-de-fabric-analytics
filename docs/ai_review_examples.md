# AI Output Review Examples

This note shows how `src/ai_review/reviewer.py` validates AI-drafted SQL and KPI commentary before human sign-off.

## Example 1: Unsafe TACOS Division (`BLOCK`)

- **Input:**
  ```sql
  SELECT ad_spend_eur / net_sales_eur AS tacos
  ```
- **Findings:**
  - `BLOCK` (`safe_division`): TACOS division lacks `NULLIF` guard against zero net sales.

## Example 2: Governed KPI Summary (`PASS`)

- **Input:**
  > Snapshot `contribution_margin_eur` includes `ad_spend_eur` and `days_of_cover`.
- **Findings:**
  - `PASS` (`baseline_checks`): No obvious metric or grain issues detected.