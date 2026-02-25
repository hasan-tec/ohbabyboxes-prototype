# Gap Analysis: Prototype vs. What Ting Actually Needs

## Honest Assessment

The prototype covers the **decision engine brain** well — but there are entire workflows from the videos it doesn't touch. Here's the full breakdown.

---

## ✅ WHAT THE PROTOTYPE COVERS

| Process | Source | How Prototype Shows It |
|---|---|---|
| Trimester calculation from due date | Video 2 (manual calendar counting) | ✅ Automatic — the 19 days + 13 weeks + 14 weeks formula |
| New customer → Welcome Kit | Meeting (Ting confirmed first box is always welcome kit) | ✅ Simulates correctly |
| No-duplicate items across full history | Job post + Video 4 (Ctrl+F checking) | ✅ Checks every item ever received |
| FIFO inventory (CB oldest → CJ newest) | Job post + meeting | ✅ Sorts by batch priority |
| Cross-platform customer memory | Meeting ("look them up via email") | ✅ Lauren Martinez case — matches by email across Shopify + Cratejoy |
| Top 3 options, not just 1 | Meeting (Ting: "more options than just one") | ✅ Returns ranked alternatives |
| Monthly "DO NOT USE" item list | Meeting + Video 4 | ✅ Report page shows blocked items per trimester |
| Pre-built vs. new curation split | Meeting (Ting: "X get pre-built, Y need new") | ✅ Report shows counts + names |
| Customer shipment history view | All sources | ✅ Customer detail page shows full timeline |
| Preference filtering (daddy items) | Video 2 (quiz Q2) | ✅ Filters kits with dad items when customer opts out |
| Kit compatibility analysis | Video 4 (checking each kit for overlaps) | ✅ Customer page shows ✅/❌ per kit |

---

## ❌ WHAT'S MISSING — From the Videos

### Video 1: Cleaning Shopify Order Data
| Manual Process | In Prototype? | Importance |
|---|---|---|
| Cross-reference cancellation list (separate sheet prepared by Alicia monthly) → strikethrough + purple highlight | ❌ No cancellation sync | 🔴 HIGH — they process cancelled orders if missed |
| Look up missing due dates from V3 Backup tab or Hello inbox | ❌ No fallback lookup for missing data | 🟡 MEDIUM — some customers don't fill quiz |
| Fix misaligned data (names/dates in wrong columns) | ❌ No data validation on ingestion | 🟢 LOW — the system would pull clean from API |

### Video 2: Processing Daily Orders
| Manual Process | In Prototype? | Importance |
|---|---|---|
| Distinguish new vs renewal via "Sales Channel" column (blank = renewal, "Online Store" = new) | ⚠️ Hardcoded in seed data, not dynamic | 🟡 MEDIUM — real system reads from Shopify |
| Create shipping labels in Pirate Ship (import → select source → create label → cheapest option) | ❌ No Pirate Ship integration | 🟡 MEDIUM — Phase 3 per our plan |
| Enter orders in VeraCore (batch label name + kit SKU) | ❌ No VeraCore integration | 🟡 MEDIUM — Phase 3 per our plan |
| Copy processed orders to V3 Backup tab | ❌ No historical backup logging | 🟢 LOW — replaced by our DB |
| Handle customers who didn't fill in quiz → reach out via email | ❌ No "incomplete data" flagging | 🟡 MEDIUM — should flag these |
| Tracking email sent to customer ~2 days after purchase | ❌ Not shown | 🟢 LOW — Pirate Ship handles this |

### Video 3: Monthly Renewals
| Manual Process | In Prototype? | Importance |
|---|---|---|
| Process Cratejoy renewals by trimester batch (filter by due date range) | ⚠️ Report shows counts, but no batch creation | 🔴 HIGH — this is the core monthly workflow |
| Batch naming convention: `BU21-11.14.24-CJ` | ❌ Not generated | 🟡 MEDIUM — useful for warehouse |
| Kit weight mapping per SKU (BU21 = 4.5 lbs etc.) | ⚠️ Data exists in seed but not displayed | 🟡 MEDIUM — needed for shipping |
| Bonus gifts for certain Cratejoy customers | ❌ Not tracked | 🟢 LOW — separate process |
| Cross-reference address changes from Hello inbox | ❌ Not tracked | 🟢 LOW — manual for now |
| International orders processed separately from domestic | ❌ No domestic/intl split | 🟡 MEDIUM — affects shipping |
| Process ~211 Shopify + ~109 Cratejoy = ~320 renewal labels/month | ⚠️ Shows customer counts but no label workflow | 🔴 HIGH — the actual monthly output |

### Video 4: Creating & Curating Products for Monthly Kits
| Manual Process | In Prototype? | Importance |
|---|---|---|
| Check 4 months backwards for duplicates (Ctrl+F in sheet) | ✅ Goes back FULL history (even better) | ✅ Covered |
| Trimester-specific curation rules (T2: less postpartum, T3: 4+ baby items, T4: hardest) | ❌ Not enforced | 🟡 MEDIUM — Ting curates manually anyway |
| Cost constraints ($10-11 without packing, $11-12 with) | ❌ Items have costs but no per-kit total shown | 🟡 MEDIUM — useful for curation |
| Check OBB inventory FIRST, then TheraBox | ❌ No dual-warehouse sourcing | 🟡 MEDIUM — affects item availability |
| Browse product catalogs + check VeraCore quantities | ❌ No live inventory lookup | 🔴 HIGH — central to curation |
| Kit build quantity recommendations ("Build 25 CG-21 kits") | ⚠️ Report shows available kits but not specific build instructions | 🔴 HIGH — Ting explicitly asked for this |
| Send formatted list to Ting on Slack for approval | ❌ No Slack/notification flow | 🟢 LOW — Google Sheets replaces this |
| Create new kit SKU in VeraCore after approval | ❌ No VeraCore write | 🟡 MEDIUM — Phase 3 |

---

## ❌ WHAT'S MISSING — From the Job Post / Meeting

| Requirement | In Prototype? | Importance |
|---|---|---|
| Google Sheets output for decisions | ❌ Shows in web UI only | 🔴 HIGH — she explicitly wants Sheets |
| Shopify/Cratejoy order tagging (assigned_kit=OBB-CG-21) | ❌ No API write-back | 🟡 MEDIUM — Phase 1 deliverable |
| Tag customers who need new curation on Shopify/Cratejoy | ❌ No tagging | 🔴 HIGH — she asked for this |
| Actual webhook endpoints (/shopify/order, /cratejoy/order) | ❌ Simulated via button clicks | 🟡 MEDIUM — understable for prototype |
| Idempotent webhook handling (safe duplicate webhooks) | ❌ Not implemented | 🟡 MEDIUM — production requirement |
| Override/approval flow (team can override any decision) | ❌ Can view but not approve/override | 🔴 HIGH — core workflow |
| Future-safety projection (don't exhaust variety for remaining months) | ⚠️ Mentioned in code but not shown in UI | 🟡 MEDIUM |
| <30 second assignment | ✅ Instant in prototype | ✅ Covered |
| API adapter pattern / Excel fallback | ❌ Not demonstrated | 🟢 LOW — architecture, not demo-able |
| Kit build instructions per trimester ("Build X of SKU Y") | ⚠️ Report shows inventory, not build commands | 🔴 HIGH |

---

## SUMMARY SCORECARD

| Category | Covered | Partially | Missing | Total |
|---|---|---|---|---|
| Core Decision Logic | 8 | 0 | 0 | 8 |
| Data Cleaning (Video 1) | 0 | 0 | 3 | 3 |
| Daily Orders (Video 2) | 1 | 1 | 5 | 7 |
| Monthly Renewals (Video 3) | 0 | 3 | 4 | 7 |
| Kit Curation (Video 4) | 1 | 1 | 5 | 7 |
| Job Post / Meeting Requirements | 1 | 2 | 7 | 10 |
| **TOTAL** | **11** | **7** | **24** | **42** |

**The prototype covers 26% of the full picture.** It nails the brain (decision engine), but misses the body (workflows, integrations, outputs).

---

## WHAT TO DO ABOUT THIS

### For the Loom Demo (RIGHT NOW):
Don't try to cover everything. **Be honest about scope:**
> "This prototype shows the DECISION ENGINE — the brain. The trimester calculation, no-duplicates logic, FIFO, and cross-platform memory. The full system would also handle cancellation filtering, Pirate Ship labels, VeraCore orders, Google Sheets output, and everything else. But this is the hardest part to build — and it works."

### For the Prototype (Quick Wins to Add):
These would take 30-60 min each and dramatically improve the demo:

1. **🔴 Google Sheets mock output** — Show what the Sheets output would look like (even as a page in the web UI displaying a table that LOOKS like a spreadsheet)
2. **🔴 Kit build recommendations** — Add "Build 25 CG-21 kits, 15 CG-22 kits" to the monthly report
3. **🔴 Override flow** — Add Approve/Override buttons on the decision page
4. **🔴 Incomplete data flagging** — Flag customers with missing due dates
5. **🟡 Batch naming** — Show `BU21-02.21.26-Shopify` format in the decision output
