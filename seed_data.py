"""
Seed data for the OBB Curation Engine Prototype
REAL DATA VERSION — Based on Ting's Kit Composition Legend, V3 Backup, and order data.

SKU Convention (from Ting):
- Prefix letters = Type/Batch of Box
  - Single letter: A-Z (oldest, no longer stocked)
  - Double letters: AA, AB... (older) → BA, BB... → CA, CB... CI, CJ (current)
  - WK = Welcome Kit (WK A < WK B < ... < WK H = current)
  - BP = special T1 box
- First digit after prefix = Trimester (1-4, where 4 = postpartum)
- Second digit = Size/Variation (1=S/Universal, 2=M, 3=L, 4=XL)
  - If no companion SKUs exist (e.g., no CI22/CI23), it's universal

Current Active SKUs (Feb 2026):
  January 2026: CI21, CI31, CI41
  February 2026: CJ21, CJ31, CJ41
  Welcome: WKH1, WKH2, WKH3, WKH4
  T1 Monthly: BP11
"""

# ─────────────────────────────────────────
# ITEMS — Real products from OBB Kit Composition Legend
# ─────────────────────────────────────────
ITEMS = [
    {"id": 1,  "name": "YOUR TEA - Glass Tumbler with Bamboo Lid",       "cost": 1.85},
    {"id": 2,  "name": "SPONGELLE - Body Wash Infused Buffer",           "cost": 1.50},
    {"id": 3,  "name": "MANNA KADAR - Champagne Charcoal Body Scrub",    "cost": 1.20},
    {"id": 4,  "name": "FAIR HAVEN - Preg-Ease",                         "cost": 1.75},
    {"id": 5,  "name": "OBB - Pregnancy Milestone Cards",                "cost": 0.90},
    {"id": 6,  "name": "KOCOSTAR - Camouflage Belly Mask",               "cost": 1.30},
    {"id": 7,  "name": "KINX - Hydration Station Fingernail Masks",      "cost": 1.10},
    {"id": 8,  "name": "AMINNAH - Pregnancy Massage Oil",                "cost": 2.10},
    {"id": 9,  "name": "AYNIL - Mama Bear Ring",                         "cost": 1.95},
    {"id": 10, "name": "MASKERAIDE - Sweet Retreat Mini-Sheet Masks",     "cost": 1.40},
    {"id": 11, "name": "OBB - Ultrasound Photo Holder",                  "cost": 0.85},
    {"id": 12, "name": "OBB - Mama Cap",                                 "cost": 1.60},
    {"id": 13, "name": "J & L NATURALS - Shine Face Mask",               "cost": 1.35},
    {"id": 14, "name": "WAY OF WILL - Brightening Face Serum",           "cost": 2.20},
    {"id": 15, "name": "FLOWER MILL - Body Melt",                        "cost": 1.45},
    {"id": 16, "name": "FLOWERED LIFE - Peppermint Everyday Balm",       "cost": 1.25},
    {"id": 17, "name": "SANCTUARY - Sandalwood + Rose Quartz Diffuser",  "cost": 1.80},
    {"id": 18, "name": "OBB - Baby's Circle Wooden Milestone Cards",     "cost": 0.95},
    {"id": 19, "name": "GRACE & STELLA - Anti Wrinkle Eye Masks",        "cost": 1.50},
    {"id": 20, "name": "FIG+YARROW - Palmorosa Charcoal Cleanser",       "cost": 1.65},
    {"id": 21, "name": "VITAMASQUES - Rose Petal Jelly Toner",           "cost": 1.55},
    {"id": 22, "name": "MAKEUP ERASER - Original Pink",                  "cost": 1.70},
    {"id": 23, "name": "OBB - New Mama Affirmation Cards",               "cost": 0.85},
    {"id": 24, "name": "OBB - Totes Preggo Tote Bag",                    "cost": 1.40},
    {"id": 25, "name": "AMINNAH - Brown Sugar Bump Scrub",               "cost": 1.90},
    {"id": 26, "name": "AMINNAH - Birthday Cake Lip Scrub",              "cost": 1.85},
    {"id": 27, "name": "ORGANIC & BOTANIC - Night Moisturizer",          "cost": 2.00},
    {"id": 28, "name": "MINDFUL MIXTURES - Quesy",                       "cost": 1.15},
    {"id": 29, "name": "RED PANTZ - Ginger Tea",                         "cost": 1.05},
    {"id": 30, "name": "OBB - Tales of the Bump Pregnancy Journal",      "cost": 1.25},
    {"id": 31, "name": "GEMMA SIMONE - 14K Gold Plated Mama Earrings",   "cost": 2.30},
    {"id": 32, "name": "BUSY BEAUTY - 2-Step Hair Refresher Kit",        "cost": 1.60},
    {"id": 33, "name": "AMINNAH - Jelly Belly Overnight Mask",           "cost": 1.95},
    {"id": 34, "name": "OBB - Hello Baby Journal",                       "cost": 1.20},
    {"id": 35, "name": "EVOLUE - Hydrating Serum",                       "cost": 2.15},
    {"id": 36, "name": "EARTH HARBOR - Sunstone Hair Revive Elixir",     "cost": 2.40},
    {"id": 37, "name": "VITAMASQUES - Super Bamboo Light Day Cream",     "cost": 1.75},
    {"id": 38, "name": "WICK+SCENTS - Lemongrass Bar Soap",              "cost": 0.95},
    {"id": 39, "name": "AYNIL - Mama Compression Socks",                 "cost": 1.85},
    {"id": 40, "name": "DUCKISH - Baby Lotion Stick",                    "cost": 1.50},
    {"id": 41, "name": "PIVOTAL - Facial Cooling Globes",                "cost": 1.90},
    {"id": 42, "name": "ESSENCE ONE - Purifying Hand Spray",             "cost": 1.10},
    {"id": 43, "name": "OBB - Mama Heart Pen",                           "cost": 0.75},
    {"id": 44, "name": "FIG & YARROW - Rose Rhassoul Clay Mask",         "cost": 1.65},
    {"id": 45, "name": "FIG & YARROW - Night Nutrient Serum",            "cost": 2.05},
    {"id": 46, "name": "GRACE & STELLA - Foaming Face Wash",             "cost": 1.45},
    {"id": 47, "name": "WAY OF WILL - Sleep Tight Oil",                  "cost": 2.10},
    {"id": 48, "name": "MOMMY & BABY - Matching Bracelet",               "cost": 1.70},
    {"id": 49, "name": "SOUL INSOLE - Shoe Bubble Pro-Lite",             "cost": 2.50},
    {"id": 50, "name": "BUOY - Easy Squeezy Electrolytes",               "cost": 1.30},
    {"id": 51, "name": "VITAMASQUES - Evening Goggle Eye Mask",          "cost": 1.45},
    {"id": 52, "name": "RIDDLE OIL - Roll On Oil",                       "cost": 2.20},
    {"id": 53, "name": "TRUST FUND - No Filter Nail Polish",             "cost": 1.80},
    {"id": 54, "name": "MOMMY'S TIME OUT MASK",                          "cost": 1.35},
    {"id": 55, "name": "NELLIE'S - 15 Load Laundry Powder",              "cost": 1.15},
    {"id": 56, "name": "MINIMO - Flawless Charcoal Face Scrub",          "cost": 1.40},
    {"id": 57, "name": "OBB - Baby Shower Invitation Cards",             "cost": 0.90},
    {"id": 58, "name": "EARTH HARBOR - Laguna Body Serum",               "cost": 2.35},
    {"id": 59, "name": "TROPIC GYAL - Scalp Treatment",                  "cost": 1.95},
    {"id": 60, "name": "ULTIMA REPLENISHER - Pure & Simple 6-Pack",      "cost": 1.80},
]


# ─────────────────────────────────────────
# THERABOX SOURCING — items pulled from TheraBox warehouse
# These come from a separate warehouse vs. OBB's own inventory
# ─────────────────────────────────────────
THERABOX_ITEM_IDS = {19, 36, 46, 51, 52, 58}
# 19 = Grace & Stella Eye Masks, 36 = Earth Harbor Hair Elixir,
# 46 = Grace & Stella Face Wash, 51 = Vitamasques Eye Mask,
# 52 = Riddle Oil, 58 = Earth Harbor Body Serum


# ─────────────────────────────────────────
# PRODUCT ALTERNATIVES — "Pipe Items"
# Either product can be used interchangeably in kit compositions
# Format: item_id → [list of acceptable substitute item_ids]
# ─────────────────────────────────────────
ALTERNATIVES = {
    14: [35],   # WAY OF WILL Face Serum ↔ EVOLUE Hydrating Serum
    35: [14],
    25: [33],   # AMINNAH Bump Scrub ↔ AMINNAH Jelly Belly Mask
    33: [25],
    2:  [56],   # SPONGELLE Body Wash ↔ MINIMO Charcoal Scrub
    56: [2],
    19: [51],   # Grace & Stella Eye Masks ↔ Vitamasques Eye Mask
    51: [19],
}


# ─────────────────────────────────────────
# BONUS GIFTS — extra items for marketplace customers
# Cratejoy customers get a small bonus with each shipment
# ─────────────────────────────────────────
BONUS_GIFTS = {
    "cratejoy": {"name": "OBB Sticker Pack + Thank You Card", "cost": 0.35},
}


# ─────────────────────────────────────────
# CANCELLED ORDERS — tracked by email
# Engine skips these customers during monthly processing
# ─────────────────────────────────────────
CANCELLED_ORDERS: list[str] = []


# ─────────────────────────────────────────
# COST CONSTRAINTS — per-kit cost target from Ting
# Each kit should cost between $10-11 retail to curate
# ─────────────────────────────────────────
KIT_COST_MIN = 10.00
KIT_COST_MAX = 11.00


# ─────────────────────────────────────────
# KITS — Real SKU format, items mapped from Legend
# Kit compositions designed to create realistic demo scenarios:
#   - T2→T3 transition customers hit overlaps in older T3 kits
#   - Long-term T3→T4 customers exhaust all T4 options
#   - Short-history customers always find valid kits via FIFO
# ─────────────────────────────────────────
KITS = [
    # ── Welcome Kits (current batch: WKH) ──
    {"sku": "WKH1", "trimester": 1, "is_welcome": True,  "qty": 30,
     "items": [1, 4, 5, 28, 29, 30, 12, 39], "weight_lbs": 3.2},
    {"sku": "WKH2", "trimester": 2, "is_welcome": True,  "qty": 455,
     "items": [8, 9, 6, 14, 15, 24, 31, 18], "weight_lbs": 3.5},
    {"sku": "WKH3", "trimester": 3, "is_welcome": True,  "qty": 80,
     "items": [33, 34, 25, 35, 17, 43, 40, 20], "weight_lbs": 3.3},
    {"sku": "WKH4", "trimester": 4, "is_welcome": True,  "qty": 45,
     "items": [23, 41, 47, 48, 50, 42, 51, 55], "weight_lbs": 3.4},

    # ── Monthly Kits T1 ──
    {"sku": "BP11",  "trimester": 1, "is_welcome": False, "qty": 8,
     "items": [11, 49, 54, 57, 58, 59, 60, 46], "weight_lbs": 2.9},

    # ── Monthly Kits T2 (oldest → newest: CH → CI → CJ) ──
    {"sku": "CH21",  "trimester": 2, "is_welcome": False, "qty": 12,
     "items": [2, 3, 7, 10, 13, 16, 21, 37], "weight_lbs": 3.4},
    {"sku": "CI21",  "trimester": 2, "is_welcome": False, "qty": 40,
     "items": [25, 26, 32, 44, 45, 52, 56, 53], "weight_lbs": 3.4},
    {"sku": "CJ21",  "trimester": 2, "is_welcome": False, "qty": 76,
     "items": [19, 27, 36, 38, 46, 58, 59, 60], "weight_lbs": 2.75},

    # ── Monthly Kits T3 (oldest → newest: CH → CI → CJ) ──
    {"sku": "CH31",  "trimester": 3, "is_welcome": False, "qty": 10,
     "items": [2, 7, 10, 22, 36, 38, 44, 52], "weight_lbs": 2.85},
    {"sku": "CI31",  "trimester": 3, "is_welcome": False, "qty": 45,
     "items": [3, 13, 16, 21, 26, 32, 56, 58], "weight_lbs": 2.85},
    {"sku": "CJ31",  "trimester": 3, "is_welcome": False, "qty": 123,
     "items": [19, 27, 46, 54, 59, 60, 49, 47], "weight_lbs": 2.80},

    # ── Monthly Kits T4 (oldest → newest: CH → CI → CJ) ──
    {"sku": "CH41",  "trimester": 4, "is_welcome": False, "qty": 8,
     "items": [2, 3, 7, 22, 36, 44, 54, 57], "weight_lbs": 3.45},
    {"sku": "CI41",  "trimester": 4, "is_welcome": False, "qty": 35,
     "items": [10, 13, 19, 27, 38, 46, 52, 59], "weight_lbs": 3.45},
    {"sku": "CJ41",  "trimester": 4, "is_welcome": False, "qty": 123,
     "items": [16, 21, 26, 32, 37, 45, 53, 60], "weight_lbs": 2.75},
]


# ─────────────────────────────────────────
# CUSTOMERS — Realistic scenarios based on V3 Backup structure
# Each showcases a different engine scenario
# ─────────────────────────────────────────
CUSTOMERS = [
    # ━━━ SCENARIO 1: Brand new Shopify customer → Welcome Kit ━━━
    {
        "id": 1,
        "name": "Emma Chen",
        "email": "emma.chen@example.com",
        "order_number": "#OBB-12501",
        "platform": "shopify",
        "sub_plan": "OBB-SUBPLAN-6",
        "due_date": "2026-08-10",       # T2
        "size": "med",
        "wants_dad_items": False,
        "baby_gender": "baby-girl",
        "shipping_city": "Austin",
        "shipping_state": "Texas",
        "shipping_zip": "78701",
        "history": [],
    },

    # ━━━ SCENARIO 2: Brand new Cratejoy customer → Welcome Kit ━━━
    {
        "id": 2,
        "name": "Jessica Park",
        "email": "jessica.park@example.com",
        "order_number": "#CJ-9102",
        "platform": "cratejoy",
        "sub_plan": "OBB-SUBPLAN-3",
        "due_date": "2026-05-01",       # T3
        "size": "sm",
        "wants_dad_items": False,
        "baby_gender": "unknown",
        "shipping_city": "Denver",
        "shipping_state": "Colorado",
        "shipping_zip": "80202",
        "history": [],
    },

    # ━━━ SCENARIO 3: T1 renewal — rare early pregnancy case ━━━
    {
        "id": 3,
        "name": "Natalie Kim",
        "email": "natalie.kim@example.com",
        "order_number": "#OBB-12398",
        "platform": "shopify",
        "sub_plan": "OBB-SUBPLAN-9",
        "due_date": "2026-11-01",       # T1 (far-out due date)
        "size": "sm",
        "wants_dad_items": False,
        "baby_gender": "unknown",
        "shipping_city": "Seattle",
        "shipping_state": "Washington",
        "shipping_zip": "98101",
        "history": [
            {"kit_sku": "WKH1", "date": "2026-01-16", "platform": "shopify"},
        ],
    },

    # ━━━ SCENARIO 4: Cross-platform memory (Cratejoy → Shopify) ━━━
    {
        "id": 4,
        "name": "Lauren Martinez",
        "email": "lauren.martinez@example.com",
        "order_number": "#OBB-12100",
        "platform": "shopify",          # Currently on Shopify
        "sub_plan": "OBB-SUBPLAN-6",
        "due_date": "2026-07-15",       # T2
        "size": "med",
        "wants_dad_items": True,
        "baby_gender": "baby-boy",
        "shipping_city": "Portland",
        "shipping_state": "Oregon",
        "shipping_zip": "97201",
        "history": [
            {"kit_sku": "WKH2", "date": "2025-12-17", "platform": "cratejoy"},
            {"kit_sku": "CH21", "date": "2026-01-16", "platform": "shopify"},
        ],
    },

    # ━━━ SCENARIO 5: T3 renewal — clean FIFO assignment ━━━
    {
        "id": 5,
        "name": "Sofia Rodriguez",
        "email": "sofia.rodriguez@example.com",
        "order_number": "#CJ-8845",
        "platform": "cratejoy",
        "sub_plan": "OBB-SUBPLAN-6",
        "due_date": "2026-05-20",       # T3
        "size": "lg",
        "wants_dad_items": False,
        "baby_gender": "baby-girl",
        "shipping_city": "Miami",
        "shipping_state": "Florida",
        "shipping_zip": "33101",
        "history": [
            {"kit_sku": "WKH3", "date": "2025-12-17", "platform": "cratejoy"},
            {"kit_sku": "CH31", "date": "2026-01-16", "platform": "cratejoy"},
        ],
    },

    # ━━━ SCENARIO 6: T2→T3 transition — FIFO override (older kits have dupes) ━━━
    {
        "id": 6,
        "name": "Amanda Davis",
        "email": "amanda.davis@example.com",
        "order_number": "#OBB-11850",
        "platform": "shopify",
        "sub_plan": "OBB-SUBPLAN-6",
        "due_date": "2026-04-05",       # T3 (progressed from T2)
        "size": "sm",
        "wants_dad_items": False,
        "baby_gender": "baby-boy",
        "shipping_city": "Nashville",
        "shipping_state": "Tennessee",
        "shipping_zip": "37201",
        "history": [
            {"kit_sku": "WKH2", "date": "2025-11-18", "platform": "shopify"},
            {"kit_sku": "CH21", "date": "2025-12-17", "platform": "shopify"},
            {"kit_sku": "CI21", "date": "2026-01-16", "platform": "shopify"},
        ],
    },

    # ━━━ SCENARIO 7: T4 renewal — clean pass (short history) ━━━
    {
        "id": 7,
        "name": "Ruby McDiarmid",
        "email": "ruby.mcdiarmid@example.com",
        "order_number": "#OBB-11600",
        "platform": "shopify",
        "sub_plan": "OBB-SUBPLAN-9",
        "due_date": "2026-03-01",       # T4 (postpartum)
        "size": "med",
        "wants_dad_items": True,
        "baby_gender": "unknown",
        "shipping_city": "Charlotte",
        "shipping_state": "North Carolina",
        "shipping_zip": "28202",
        "history": [
            {"kit_sku": "WKH4", "date": "2025-12-17", "platform": "shopify"},
            {"kit_sku": "CH41", "date": "2026-01-16", "platform": "shopify"},
        ],
    },

    # ━━━ SCENARIO 8: Long-term subscriber — ALL T4 kits overlap → needs curation ━━━
    {
        "id": 8,
        "name": "Tricia Flannery",
        "email": "tricia.flannery@example.com",
        "order_number": "#OBB-11254",
        "platform": "shopify",
        "sub_plan": "OBB-SUBPLAN-6",
        "due_date": "2025-06-15",       # Way past due → T4
        "size": "sm",
        "wants_dad_items": False,
        "baby_gender": "baby-girl",
        "shipping_city": "Summerville",
        "shipping_state": "South Carolina",
        "shipping_zip": "29485",
        "history": [
            {"kit_sku": "WKH3", "date": "2025-09-15", "platform": "shopify"},
            {"kit_sku": "CH31", "date": "2025-10-15", "platform": "shopify"},
            {"kit_sku": "CI31", "date": "2025-11-18", "platform": "shopify"},
        ],
    },

    # ━━━ SCENARIO 9: CANCELLED subscription — should be skipped ━━━
    {
        "id": 9,
        "name": "Karen Thompson",
        "email": "karen.thompson@example.com",
        "order_number": "#OBB-12789",
        "platform": "shopify",
        "sub_plan": "OBB-SUBPLAN-3",
        "due_date": "2026-06-20",
        "size": "med",
        "wants_dad_items": False,
        "baby_gender": "baby-girl",
        "shipping_city": "Boston",
        "shipping_state": "Massachusetts",
        "shipping_zip": "02101",
        "shipping_country": "United States",
        "status": "cancelled",
        "history": [
            {"kit_sku": "WKH2", "date": "2026-01-16", "platform": "shopify"},
        ],
    },

    # ━━━ SCENARIO 10: INCOMPLETE DATA — missing due date or size ━━━
    {
        "id": 10,
        "name": "Incomplete Irene",
        "email": "irene.missing@example.com",
        "order_number": "#CJ-9501",
        "platform": "cratejoy",
        "sub_plan": "OBB-SUBPLAN-1",
        "due_date": "",              # MISSING — needs manual entry
        "size": "",                  # MISSING — needs quiz response
        "wants_dad_items": False,
        "baby_gender": "unknown",
        "shipping_city": "Chicago",
        "shipping_state": "Illinois",
        "shipping_zip": "60601",
        "shipping_country": "United States",
        "status": "incomplete",
        "history": [],
    },

    # ━━━ SCENARIO 11: INTERNATIONAL customer — different shipping ━━━
    {
        "id": 11,
        "name": "Yuki Tanaka",
        "email": "yuki.tanaka@example.jp",
        "order_number": "#OBB-12900",
        "platform": "shopify",
        "sub_plan": "OBB-SUBPLAN-6",
        "due_date": "2026-07-01",
        "size": "sm",
        "wants_dad_items": False,
        "baby_gender": "unknown",
        "shipping_city": "Tokyo",
        "shipping_state": "Tokyo",
        "shipping_zip": "100-0001",
        "shipping_country": "Japan",
        "status": "active",
        "history": [],
    },
]


# ─────────────────────────────────────────
# SIZE MAP — Quiz answer → display label
# ─────────────────────────────────────────
SIZE_MAP = {
    "sm": "Small",
    "med": "Medium",
    "lg": "Large",
    "xl": "XL",
    "xxl": "XXL",
}

# Size code mapping — SKU digit → customer size
SIZE_CODE_MAP = {
    1: ["sm", "med", "lg", "xl", "xxl"],  # Universal — fits all
    2: ["med"],
    3: ["lg"],
    4: ["xl", "xxl"],
}


# ─────────────────────────────────────────
# Post-process: compute item_names, kit_cost, source, size_code
# ─────────────────────────────────────────
_item_lookup = {i["id"]: i for i in ITEMS}
for kit in KITS:
    kit["item_names"] = [_item_lookup[tid]["name"] for tid in kit["items"]]
    kit["kit_cost"] = round(sum(_item_lookup[tid]["cost"] for tid in kit["items"]), 2)
    # Parse size_code from SKU (second digit)
    import re as _re
    _m = _re.match(r"^[A-Z]+\d(\d)$", kit["sku"].upper())
    kit["size_code"] = int(_m.group(1)) if _m else 1

# Add source field to items (OBB vs TheraBox)
for item in ITEMS:
    item["source"] = "therabox" if item["id"] in THERABOX_ITEM_IDS else "obb"

# Ensure all customers have shipping_country and status
for c in CUSTOMERS:
    if "shipping_country" not in c:
        c["shipping_country"] = "United States"
    if "status" not in c:
        c["status"] = "active"

# Auto-populate cancelled orders list
for c in CUSTOMERS:
    if c.get("status") == "cancelled" and c["email"] not in CANCELLED_ORDERS:
        CANCELLED_ORDERS.append(c["email"])
