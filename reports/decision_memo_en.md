# Decision Memo: Inventory & Reorder Risk (Amazon DE)

**Date:** 2026-11-29  
**Objective:** Prevent stockouts on fast-moving ASINs and review working capital tied up in overstocked inventory.

## Key Takeaways
- **Urgent Reorder Needed (`URGENT_REORDER`):**
  - **B0DE004 (Food):** 0 sellable units (0.0 days of cover) — lost sales are occurring now.
  - **B0DE001 (Food):** 226 sellable units (7.8 days of cover at ~29.1 units/day).
  - **B0DE003 (Household Goods):** 241 sellable units (8.9 days of cover at ~27.2 units/day).
- **Overstock / Cashflow Review (`HEALTHY` with high cover):**
  - **B0DE005 (Household Goods):** 1,164 sellable units (73.4 days of cover) — review ad spend (TACOS) and FBA storage costs before approving further replenishment.

## Recommended Next Steps
1. Align with purchasing and logistics on supplier lead times and FBA inbound slots for `B0DE004`, `B0DE001`, and `B0DE003`.
2. Connect the `sellable_units = 0` data quality alert to ad campaign pausing so PPC budget is not wasted on out-of-stock ASINs.