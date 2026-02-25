# Oh Baby Boxes — AI Curation Engine
## Data & Information Request

**Prepared by:** Hasan Anas
**Date:** February 21, 2026
**For:** Ting Ting Jiang, Oh Baby Boxes

---

Hi Ting,

Thank you for the call and the Loom videos — I've gone through all of them in detail and have a strong understanding of your daily order processing, monthly renewal batching, and kit curation workflow.

To finalize my proposal and build an accurate prototype tailored to your actual data, I'd love to get a few things from you. I've organized everything below.

---

## 1. Spreadsheets & Data Exports

These will help me understand your exact data structure and build a prototype using realistic formats.

| # | What I Need | Why | Notes |
|---|-------------|-----|-------|
| 1 | **Kit Composition Legend** | This is the sheet that maps each kit SKU to its items (e.g., CG-21 = Stretch Cream, Belly Oil, Tea, etc.). It's the core of the duplicate-checking engine. | If it has multiple tabs, the full workbook would be ideal. Feel free to export as Excel or share the Google Sheet directly. |
| 2 | **V3 Backup Tab (Historical Orders)** | The running log of which customer received which kit and when. This becomes the customer "memory" in the system. | You can redact customer names/emails if preferred — I mainly need to see the column structure and a sample of rows. |
| 3 | **One Month's Order Spreadsheet** | A sample month of the Shopify order data sheet (like the one in the Loom videos). I need to see the columns, how quiz answers appear, and the general layout. | One month is enough. Can be a recent or older month. |
| 4 | **One Month's Cancellation List** | The list your team prepares monthly for cross-referencing cancelled orders. I need to see the format so the system can automate that filtering. | Just one sample month. |
| 5 | **Current Kit Inventory Snapshot** | How many units of each kit SKU are currently in stock. Can be a VeraCore export or even a quick manual list. | Example: CG-21 = 25 units, CJ-31 = 40 units, etc. |
| 6 | **Monthly Order Volume by Trimester** | Approximate counts of how many orders you process per trimester each month (e.g., 74 T2, 134 T3, 135 T4). | Can be rough estimates from memory — doesn't need to be exact. |

> **Privacy note:** Feel free to redact or anonymize any sensitive customer information. I only need to see the data structure and format, not actual customer details.

---

## 2. Screenshots

These take 30 seconds and save me hours of guessing.

| # | What I Need | Why |
|---|-------------|-----|
| 7 | **A Shopify order page showing the quiz fields** | I need to see where the due date, clothing size, and daddy items preference are stored — are they metafields, order notes, or line item properties? Blur the customer name if needed. |
| 8 | **A Cratejoy subscription profile showing custom fields** | Same idea — where does Cratejoy store the due date and preferences? |
| 9 | **A VeraCore Product Detail Report** (if easy to pull) | So I can see how inventory is structured and what fields are available per kit SKU. |

---

## 3. Clarifying Questions

A quick reply on these will help me scope everything accurately.

**Kits:**

1. **SKU naming convention** — I noticed codes like BU21, B31, BO41, and V041 in the videos. Can you confirm the current naming pattern so I map them correctly in the system?

2. **Kit sizes** — Do kits come in separate SKUs per size (e.g., CG-21-S, CG-21-M), or is it one kit SKU where only the clothing items inside get swapped based on the customer's size?

3. **Kit variety** — Roughly how many different kit SKUs exist per trimester at any given time? 2-3? More?

**Duplicate checking:**

4. **History window** — Should the engine check a customer's entire subscription history for duplicate items, or just the last 4 months? I noticed both mentioned and want to confirm which you prefer.

**Tech:**

5. **Subscription app** — Which app handles subscriptions on Shopify? (ReCharge, Bold, Loop, or native Shopify Subscriptions?) This affects how renewals are detected.

**Output:**

6. **Preferred format** — For the monthly curation report (the "DO NOT USE" list, kit build quantities, etc.), would you want the output in Google Sheets, a simple web dashboard, or both?

7. **Kit build instructions** — When the report says "build X new kits for Trimester 3 this month," do you want specific quantity recommendations, or just the customer counts so your team decides the build numbers?

---

## What Happens Next

Once I have the items above, I will:

1. Build a working prototype using your actual data formats and SKU naming
2. Demonstrate the trimester calculation, duplicate checking, FIFO assignment, and cross-platform memory with realistic scenarios
3. Finalize the proposal with an accurate scope, timeline, and pricing

I only need items 1-2 and the screenshots to get started. Everything else can follow as we go.

Happy to hop on a quick call if anything needs clarification.

Best,
Hasan
