# Loom Recording Script — OBB Curation Engine Prototype Demo

## Before Recording
1. Make sure the server is running (`python app.py` in the `obb-prototype` folder)
2. Open **http://127.0.0.1:8000** in Chrome
3. Open Loom → Screen + Cam (or Screen only)
4. **Target length: 3-4 minutes** (keep it tight — Ting is busy)

---

## INTRO (15 seconds)
> "Hey Ting! After our call, I went ahead and built a working prototype of the curation engine so you can see exactly what I'm proposing. This is running locally with simulated data — no real customer data — but it shows the actual logic I'd build for you."

---

## SCENE 1: Dashboard Overview (30 seconds)

**What to show:** The main dashboard at `/`

**What to say:**
> "This is the dashboard. You can see all customers across Shopify AND Cratejoy in one place. Each customer shows their trimester, size, platform, and how many kits and items they've already received."

**What to point at:**
- The customer table — hover over a few rows
- Point out the **Platform** column (green = Shopify, orange = Cratejoy)
- Point out the **History** column (shows "3 kits / 18 items" etc.)
- Point out "New Customer" vs "Renewal" badges
- Scroll down briefly to show the **Kit Inventory** section
- Point out the FIFO ordering: **CB (oldest, red) → CG (middle, yellow) → CJ (newest)**

---

## SCENE 2: New Customer — Welcome Kit (30 seconds)

**Action:** Click "⚡ Simulate" on **Sarah Johnson** (customer #1 — new customer)

**What to say:**
> "Let's simulate a new order coming in. Sarah just signed up on Shopify. Watch — the engine calculates her trimester from her due date, sees she's a new customer, and automatically assigns her the right Welcome Kit. No thinking needed for new customers — it's instant."

**What to point at:**
- The green "🆕 New Customer" badge
- The trimester calculation
- The Welcome Kit assignment with 100% confidence
- The explanation text

**Then:** Click "← Back to Dashboard"

---

## SCENE 3: Renewal — The Interesting Case (60 seconds)

**Action:** Click "⚡ Simulate" on **Amanda Davis** (customer #7 — 6-month subscriber)

**What to say:**
> "Now here's where it gets interesting. Amanda has been subscribed for 6 months. She's received 6 kits with dozens of items. The engine has to find a kit where NONE of the items overlap with anything she's received before."

**What to point at:**
- The "🔄 Renewal" badge
- The items explanation line ("Customer has received X unique items")
- **The top recommendation** — show the green card with confidence bar
- **An alternative option** — "the engine gives you 3 options, not just 1, like you asked"
- **If there's a red/warning card** — "this kit is flagged because it has duplicate items — see the red tags showing exactly WHICH items would be duplicates"
- The **Shipment History** at the bottom — "every kit she's ever received, across every platform"

---

## SCENE 4: Cross-Platform Memory (45 seconds)

**Action:** Click "← Back" then click customer name **Lauren Martinez** (customer #9) to go to `/customer/9`

**What to say:**
> "This is the case you were worried about — customers who exist on BOTH Shopify and Cratejoy. Lauren started on Cratejoy, then switched to Shopify. The engine matches them by email and sees ALL their history across both platforms."

**What to point at:**
- The customer profile showing platform = Shopify
- The **"Items Already Received"** section — red badges showing blocked items
- The **Kit Compatibility Analysis** — shows each kit with ✅ VALID or ❌ DUPLICATE
- Point out specific duplicate items flagged in red
- The **Shipment Timeline** — shows kits from Cratejoy AND Shopify

> "So she'll never get a duplicate item, even if she switches platforms. That's the cross-platform memory."

**Then:** Click "⚡ Run Engine" button on this page to show the decision

---

## SCENE 5: Monthly Curation Report (45 seconds)

**Action:** Click "← Dashboard" then click "📊 Monthly Report" button in the header

**What to say:**
> "This is the report you'd get on the 1st of every month — exactly what you described. For each trimester, it tells you three things:"

**What to point at:**
1. **"X pre-built, Y new curation"** — "52 customers can get existing kits, 22 need new ones"
2. **DO NOT USE section** — "These red tags are items you CANNOT use in new kits this month because customers would get duplicates"
3. **Available kits** — "These are the pre-built kits you have available with quantities"

> "So you'd look at the 'DO NOT USE' list, manually curate new kits avoiding those items, and then just fill in a Google Sheet with the new kit's items — same way you already track it. The system picks it up and updates the rules for next month. It handles the rules, you handle the creativity."

---

## CLOSING (15 seconds)

> "This is a prototype with fake data — the real version would pull directly from your Shopify and Cratejoy APIs, calculate trimesters automatically using the formula from your operations videos, and output everything to Google Sheets for your team to review. I can have the MVP ready in 2-3 weeks. Let me know what you think!"

---

## Pro Tips for the Recording
- **Keep your mouse moving** — hover over things you're talking about
- **Zoom in** on the important parts (Ctrl + scroll wheel in Chrome)
- **Don't apologize** for it being a prototype — be confident
- **Highlight the pain points it solves** — "no more counting 19 days on a calendar", "no more Ctrl+F for duplicates"
- **Speed** — this should feel like a quick confident walkthrough, not a training video
- End Loom, trim the beginning/end, share the link

---

## Quick Links to Hit in Order
1. `http://127.0.0.1:8000/` — Dashboard
2. Click Simulate on Sarah (#1) — New customer → Welcome Kit
3. Back to Dashboard
4. Click Simulate on Amanda (#7) — 6-month renewal → Full engine
5. Back to Dashboard
6. Click on "Lauren Martinez" name → Customer detail page
7. Click "Run Engine" on Lauren's page → Cross-platform decision
8. Back to Dashboard → Click "Monthly Report"
9. Done!
