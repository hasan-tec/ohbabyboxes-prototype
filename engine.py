"""
OBB Curation Engine — Decision Engine
REAL DATA VERSION — Implements Ting's alphabetical FIFO, full-history duplicate
checking, trimester calculation from ship date, and batch name generation.

Gap features implemented:
  1. Google Sheets output format
  2. Cancellation sync — skip cancelled customers
  3. Size variant matching — SKU digit 2 maps to customer size
  4. Product alternatives — pipe items treated as same during dupe check
  5. Incomplete data flagging — missing due date or size
  6. International / domestic split
  7. TheraBox dual-warehouse sourcing info
  8. Bonus gifts for Cratejoy customers
  9. Cost constraints — flag kits outside $10-11 target
"""

from datetime import date, timedelta
import re
import json
import csv
import io


# ═══════════════════════════════════════════
# STEP 1: Trimester Calculation
# Formula from Ting's Loom Videos (Video 2 & 3):
#   ship_date + 19 days          = T4 cutoff (postpartum if due before this)
#   T4 cutoff + 13 weeks         = T3 boundary
#   T3 boundary + 14 weeks       = T2 boundary
#   beyond T2 boundary           = T1
# ═══════════════════════════════════════════
def calculate_trimester(due_date_str, ship_date=None):
    if ship_date is None:
        ship_date = date.today()

    due = date.fromisoformat(due_date_str)

    t4_cutoff   = ship_date + timedelta(days=19)
    t3_boundary = t4_cutoff + timedelta(weeks=13)
    t2_boundary = t3_boundary + timedelta(weeks=14)

    if due <= t4_cutoff:
        return 4
    elif due <= t3_boundary:
        return 3
    elif due <= t2_boundary:
        return 2
    else:
        return 1


TRIMESTER_LABELS = {1: "Trimester 1", 2: "Trimester 2", 3: "Trimester 3", 4: "Postpartum (T4)"}


# ═══════════════════════════════════════════
# STEP 2: SKU Priority (FIFO)
# From Ting: "A-Z single = oldest, then AA, AB... BA, BB... CA, CB..."
# So: A(65) < B(66) < ... < Z(90) < AA < AB < ... < BA < BB < ... < CI < CJ
# Welcome kits: WK < WK A < WK B < ... < WK H
# ═══════════════════════════════════════════
def get_sku_priority(sku):
    """Return a numeric priority — lower = older = ship first."""
    sku_upper = sku.upper().replace(" ", "").replace("-", "")

    # Welcome Kits: WKH1 → parse the letter after WK
    if sku_upper.startswith("WK"):
        rest = sku_upper[2:]
        if not rest or rest[0].isdigit():
            return 0   # WK11, WK21 etc — oldest welcome kits
        return ord(rest[0]) - ord('A') + 1  # WKA=1, WKB=2, ..., WKH=8

    # Special prefix: BP
    if sku_upper.startswith("BP"):
        return 500  # Between old and new monthly kits

    # Monthly kits: extract the letter prefix before the digits
    match = re.match(r"^([A-Z]+)", sku_upper)
    if not match:
        return 9999
    prefix = match.group(1)

    # Single letter (A-Z) — oldest batch (no longer stocked)
    if len(prefix) == 1:
        return 100 + ord(prefix[0])

    # Double letter (AA, AB, ..., BA, ..., CI, CJ)
    if len(prefix) == 2:
        p1 = ord(prefix[0]) - ord('A')
        p2 = ord(prefix[1]) - ord('A')
        return 1000 + (p1 * 26) + p2

    return 9999


def parse_sku(sku):
    """Parse a SKU into its components."""
    sku_upper = sku.upper().replace(" ", "").replace("-", "")

    is_welcome = sku_upper.startswith("WK")

    # Extract prefix and digits
    match = re.match(r"^([A-Z]+)(\d+)$", sku_upper)
    if not match:
        return {"prefix": sku_upper, "trimester": 0, "size_code": 0, "is_welcome": is_welcome}

    prefix = match.group(1)
    digits = match.group(2)

    trimester = int(digits[0]) if len(digits) >= 1 else 0
    size_code = int(digits[1]) if len(digits) >= 2 else 1

    return {
        "prefix": prefix,
        "trimester": trimester,
        "size_code": size_code,
        "is_welcome": is_welcome,
    }


# ═══════════════════════════════════════════
# STEP 3: Batch Name Generator
# Format from Ting's Pirate Ship: "CI21 011626 SF"
# = Kit SKU + ship date (MMDDYY) + platform code (SF/CJ)
# ═══════════════════════════════════════════
def generate_batch_name(kit_sku, ship_date=None, platform="shopify"):
    if ship_date is None:
        ship_date = date.today()
    date_str = ship_date.strftime("%m%d%y")
    plat_code = "SF" if platform.lower() == "shopify" else "CJ"
    return f"{kit_sku} {date_str} {plat_code}"


# ═══════════════════════════════════════════
# GAP FEATURE: Customer Validation
# Flags incomplete data, cancellations, international
# ═══════════════════════════════════════════
def validate_customer(customer):
    """Check for data issues. Returns dict of flags."""
    flags = []
    status = customer.get("status", "active")

    # Cancelled check
    is_cancelled = status == "cancelled"
    if is_cancelled:
        flags.append("🚫 Cancelled")

    # Incomplete data check
    has_due_date = bool(customer.get("due_date", "").strip())
    has_size = bool(customer.get("size", "").strip())
    is_incomplete = not has_due_date or not has_size
    if not has_due_date:
        flags.append("⚠️ Missing due date")
    if not has_size:
        flags.append("⚠️ Missing size")

    # International check
    country = customer.get("shipping_country", "United States")
    is_international = country != "United States"
    if is_international:
        flags.append(f"🌍 International ({country})")

    return {
        "is_cancelled": is_cancelled,
        "is_incomplete": is_incomplete,
        "is_international": is_international,
        "has_due_date": has_due_date,
        "has_size": has_size,
        "country": country,
        "flags": flags,
        "can_process": not is_cancelled and has_due_date,
    }


def get_bonus_gift(customer, bonus_gifts):
    """Return bonus gift info if customer qualifies (Cratejoy customers)."""
    platform = customer.get("platform", "")
    if platform in bonus_gifts:
        return bonus_gifts[platform]
    return None


def check_cost_constraint(kit_cost, cost_min=10.0, cost_max=11.0):
    """Check if kit cost is within Ting's $10-11 target."""
    if kit_cost < cost_min:
        return {"in_range": False, "status": "under", "message": f"${kit_cost:.2f} is under ${cost_min:.2f} target"}
    elif kit_cost > cost_max:
        return {"in_range": False, "status": "over", "message": f"${kit_cost:.2f} exceeds ${cost_max:.2f} target"}
    return {"in_range": True, "status": "ok", "message": f"${kit_cost:.2f} — within target"}


def get_size_match(customer_size, kit_size_code, size_code_map):
    """Check if a kit's size code matches the customer's size."""
    acceptable = size_code_map.get(kit_size_code, [])
    if not acceptable:
        return True  # Unknown size code = universal
    return customer_size in acceptable


def get_therabox_items(kit, items_db, therabox_ids):
    """Return list of items in a kit that come from TheraBox warehouse."""
    tb_items = []
    for tid in kit.get("items", []):
        if tid in therabox_ids:
            item = next((i for i in items_db if i["id"] == tid), None)
            if item:
                tb_items.append(item["name"])
    return tb_items


# ═══════════════════════════════════════════
# STEP 4: Simulated Webhook Payload
# Shows what a real Shopify/Cratejoy webhook would look like
# ═══════════════════════════════════════════
def build_webhook_payload(customer):
    """Build a simulated webhook payload for demo purposes."""
    is_new = len(customer.get("history", [])) == 0
    return {
        "source": customer["platform"],
        "event": "order/created" if is_new else "subscription/renewed",
        "order_number": customer.get("order_number", "N/A"),
        "customer": {
            "email": customer["email"],
            "name": customer["name"],
            "shipping_address": {
                "city": customer.get("shipping_city", ""),
                "state": customer.get("shipping_state", ""),
                "zip": customer.get("shipping_zip", ""),
            },
        },
        "quiz_responses": {
            "Q1_received_before": "yes" if not is_new else "no",
            "Q2_daddy_items": "yes-daddy-to-be" if customer.get("wants_dad_items") else "no",
            "Q3_baby_gender": customer.get("baby_gender", "unknown"),
            "Q4_size": customer.get("size", "med"),
            "Q5_due_date": customer["due_date"],
        },
        "subscription": {
            "plan": customer.get("sub_plan", "OBB-SUBPLAN-1"),
            "type": "new" if is_new else "renewal",
        },
    }


# ═══════════════════════════════════════════
# STEP 5: Main Decision Engine
# For each customer:
#   1. Calculate current trimester
#   2. Collect ALL items ever received (full history)
#   3. Filter kits by trimester + welcome/renewal rules
#   4. Check each kit for duplicate items
#   5. Sort by FIFO (oldest first), valid first
#   6. Return top 3 options with explanations
# ═══════════════════════════════════════════
def assign_kit(customer, kits, items_db, alternatives=None, size_code_map=None,
               therabox_ids=None, bonus_gifts=None, cost_min=10.0, cost_max=11.0):
    target_trimester = calculate_trimester(customer["due_date"]) if customer.get("due_date") else None
    is_new = len(customer.get("history", [])) == 0
    if alternatives is None:
        alternatives = {}
    if size_code_map is None:
        size_code_map = {}
    if therabox_ids is None:
        therabox_ids = set()
    if bonus_gifts is None:
        bonus_gifts = {}

    # Validate customer data
    validation = validate_customer(customer)

    # If can't process (cancelled or missing due date), return early
    if not validation["can_process"]:
        bonus = get_bonus_gift(customer, bonus_gifts)
        return {
            "customer": customer["name"],
            "customer_email": customer["email"],
            "order_number": customer.get("order_number", "N/A"),
            "platform": customer["platform"],
            "trimester": None,
            "trimester_label": "Unknown",
            "is_new_customer": is_new,
            "items_received_count": 0,
            "kits_received_count": len(customer.get("history", [])),
            "items_explanation": " | ".join(validation["flags"]) if validation["flags"] else "Cannot process.",
            "needs_new_curation": True,
            "received_kits": customer.get("history", []),
            "decisions": [],
            "webhook_payload": json.dumps(build_webhook_payload(customer), indent=2),
            "validation": validation,
            "bonus_gift": bonus,
            "is_international": validation["is_international"],
            "country": validation["country"],
        }

    # 1. Collect ALL received item IDs AND names (full subscription history)
    received_item_names = set()
    received_item_ids = set()
    received_kit_skus = []
    for h in customer.get("history", []):
        past_kit = next((k for k in kits if k["sku"] == h["kit_sku"]), None)
        if past_kit:
            received_item_names.update(past_kit["item_names"])
            received_item_ids.update(past_kit["items"])
        received_kit_skus.append(h["kit_sku"])

    # Expand received items with their alternatives
    # If customer received item 14, also block item 35 (its alternative)
    expanded_received_ids = set(received_item_ids)
    for rid in received_item_ids:
        alts = alternatives.get(rid, [])
        expanded_received_ids.update(alts)
    expanded_received_names = set()
    for eid in expanded_received_ids:
        item = next((i for i in items_db if i["id"] == eid), None)
        if item:
            expanded_received_names.add(item["name"])

    # 2. Filter and score kits
    customer_size = customer.get("size", "")
    scored_kits = []
    for kit in kits:
        # Must match trimester
        if kit["trimester"] != target_trimester:
            continue
        # Welcome kit rules
        if is_new and not kit.get("is_welcome"):
            continue
        if not is_new and kit.get("is_welcome"):
            continue
        # Out of stock
        if kit["qty"] <= 0:
            continue
        # Size matching — if customer has size and kit has specific size_code
        kit_sc = kit.get("size_code", 1)
        size_ok = get_size_match(customer_size, kit_sc, size_code_map) if customer_size else True

        # Duplicate check — using expanded items (with alternatives)
        overlaps = [item for item in kit["item_names"] if item in expanded_received_names]

        # Cost constraint
        kit_cost_check = check_cost_constraint(kit.get("kit_cost", 0), cost_min, cost_max)

        # TheraBox items in this kit
        tb_items = get_therabox_items(kit, items_db, therabox_ids)

        scored_kits.append({
            "kit": kit,
            "overlaps": overlaps,
            "overlap_count": len(overlaps),
            "is_valid": len(overlaps) == 0 and size_ok,
            "size_ok": size_ok,
            "priority": get_sku_priority(kit["sku"]),
            "cost_check": kit_cost_check,
            "therabox_items": tb_items,
        })

    # 3. Sort: valid first, then by FIFO priority (oldest first)
    scored_kits.sort(key=lambda x: (not x["is_valid"], x["priority"]))

    # 4. Build top-3 decision options
    decisions = []
    for i, scored in enumerate(scored_kits[:3]):
        kit = scored["kit"]
        cost_info = scored["cost_check"]
        if scored["is_valid"]:
            if i == 0:
                conf = 0.95
                expl = f"✅ RECOMMENDED — {kit['sku']} (oldest valid kit, FIFO). No duplicate items. {kit['qty']} in stock."
            else:
                conf = 0.85 - i * 0.1
                expl = f"✅ ALTERNATIVE — {kit['sku']}. No duplicate items. {kit['qty']} in stock."
        elif not scored["size_ok"]:
            conf = 0.20
            expl = f"⚠️ SIZE MISMATCH — {kit['sku']} (size code {kit['kit'].get('size_code', 1)}) doesn't match customer size '{customer_size}'."
        else:
            conf = 0.10
            dupe_list = ", ".join(scored["overlaps"][:5])
            expl = f"⚠️ NOT VALID — {kit['sku']} has {scored['overlap_count']} duplicate item(s): {dupe_list}"

        # Add cost constraint info
        if not cost_info["in_range"]:
            expl += f" | 💰 {cost_info['message']}"

        # Add TheraBox sourcing note
        if scored["therabox_items"]:
            expl += f" | 📦 TheraBox items: {', '.join(scored['therabox_items'][:3])}"

        decisions.append({
            "kit_sku": kit["sku"],
            "kit_weight": kit.get("weight_lbs", 0),
            "kit_cost": kit.get("kit_cost", 0),
            "explanation": expl,
            "confidence": f"{int(conf * 100)}%",
            "confidence_val": conf,
            "overlapping_items": scored["overlaps"],
            "is_welcome_kit": kit.get("is_welcome", False),
            "batch_name": generate_batch_name(kit["sku"], platform=customer["platform"]),
            "cost_check": cost_info,
            "therabox_items": scored["therabox_items"],
            "size_ok": scored["size_ok"],
        })

    # 5. Build simulated webhook payload
    webhook = build_webhook_payload(customer)

    # 6. Bonus gift check
    bonus = get_bonus_gift(customer, bonus_gifts)

    return {
        "customer": customer["name"],
        "customer_email": customer["email"],
        "order_number": customer.get("order_number", "N/A"),
        "platform": customer["platform"],
        "trimester": target_trimester,
        "trimester_label": TRIMESTER_LABELS.get(target_trimester, f"T{target_trimester}"),
        "is_new_customer": is_new,
        "items_received_count": len(received_item_names),
        "kits_received_count": len(received_kit_skus),
        "items_explanation": (
            f"New customer — no prior history."
            if is_new
            else f"Checked {len(received_item_names)} items across {len(received_kit_skus)} previous kits. ({len(expanded_received_names)} with alternatives blocked)"
        ),
        "needs_new_curation": len(decisions) == 0 or all(d["confidence_val"] < 0.5 for d in decisions),
        "received_kits": customer.get("history", []),
        "decisions": decisions,
        "webhook_payload": json.dumps(webhook, indent=2),
        "validation": validation,
        "bonus_gift": bonus,
        "is_international": validation["is_international"],
        "country": validation["country"],
    }


# ═══════════════════════════════════════════
# STEP 6: Monthly Curation Report
# Generates the full report Ting wants:
#   - Per-trimester customer counts
#   - Who can use existing kits vs. needs new curation
#   - DO NOT USE items list
#   - Build instructions
#   - Suggested Pirate Ship batch names
# ═══════════════════════════════════════════
def generate_monthly_report(customers, kits, items_db, ship_date=None,
                            alternatives=None, size_code_map=None,
                            therabox_ids=None, bonus_gifts=None,
                            cost_min=10.0, cost_max=11.0,
                            cancelled_orders=None):
    if ship_date is None:
        ship_date = date.today()
    if cancelled_orders is None:
        cancelled_orders = []

    # Separate customers by status
    active_customers = []
    cancelled_list = []
    incomplete_list = []
    international_list = []
    domestic_list = []

    for c in customers:
        val = validate_customer(c)
        if val["is_cancelled"]:
            cancelled_list.append(c)
            continue
        if val["is_incomplete"]:
            incomplete_list.append(c)
            continue
        if val["is_international"]:
            international_list.append(c)
        else:
            domestic_list.append(c)
        active_customers.append(c)

    report = {
        "ship_date": ship_date.isoformat(),
        "ship_date_display": ship_date.strftime("%B %d, %Y"),
        "trimesters": {},
        "total_customers": len(active_customers),
        "total_existing": 0,
        "total_new_curation": 0,
        "cancelled_count": len(cancelled_list),
        "cancelled_names": [c["name"] for c in cancelled_list],
        "incomplete_count": len(incomplete_list),
        "incomplete_names": [c["name"] for c in incomplete_list],
        "international_count": len(international_list),
        "international_names": [c["name"] for c in international_list],
        "domestic_count": len(domestic_list),
        "cost_min": cost_min,
        "cost_max": cost_max,
    }

    for t in [1, 2, 3, 4]:
        t_label = TRIMESTER_LABELS[t]

        # Find active customers in this trimester
        t_customers = []
        for c in active_customers:
            if calculate_trimester(c["due_date"], ship_date) == t:
                result = assign_kit(c, kits, items_db,
                                    alternatives=alternatives,
                                    size_code_map=size_code_map,
                                    therabox_ids=therabox_ids,
                                    bonus_gifts=bonus_gifts,
                                    cost_min=cost_min,
                                    cost_max=cost_max)
                t_customers.append(result)

        if not t_customers:
            continue

        can_use = [c for c in t_customers if not c["needs_new_curation"]]
        needs_new = [c for c in t_customers if c["needs_new_curation"]]

        report["total_existing"] += len(can_use)
        report["total_new_curation"] += len(needs_new)

        # Collect ALL items received by customers in this trimester (DO NOT USE list)
        blocked_items = set()
        for c in t_customers:
            cust_data = next((cu for cu in customers if cu["name"] == c["customer"]), None)
            if cust_data:
                for h in cust_data.get("history", []):
                    pk = next((k for k in kits if k["sku"] == h["kit_sku"]), None)
                    if pk:
                        blocked_items.update(pk["item_names"])

        # Build instructions — which kits to ship and how many
        build_instructions = []
        kit_assignments = {}  # kit_sku → count
        for c in can_use:
            if c["decisions"]:
                top_sku = c["decisions"][0]["kit_sku"]
                kit_assignments[top_sku] = kit_assignments.get(top_sku, 0) + 1

        for sku, count in sorted(kit_assignments.items(), key=lambda x: get_sku_priority(x[0])):
            kit_data = next((k for k in kits if k["sku"] == sku), {})
            build_instructions.append({
                "action": "SHIP_EXISTING",
                "kit_sku": sku,
                "quantity": count,
                "in_stock": kit_data.get("qty", 0),
                "weight": kit_data.get("weight_lbs", 0),
                "batch_name_sf": generate_batch_name(sku, ship_date, "shopify"),
                "batch_name_cj": generate_batch_name(sku, ship_date, "cratejoy"),
            })

        if needs_new:
            build_instructions.append({
                "action": "CURATE_NEW",
                "kit_sku": f"NEW-T{t}",
                "quantity": len(needs_new),
                "in_stock": 0,
                "weight": 0,
                "note": f"Need new T{t} kit — these {len(needs_new)} customer(s) have duplicates with all existing kits",
            })

        # Available kits for this trimester with cost constraint flags
        avail_kits = []
        for k in kits:
            if k["trimester"] == t and not k.get("is_welcome"):
                cost_chk = check_cost_constraint(k.get("kit_cost", 0), cost_min, cost_max)
                tb_items_in_kit = get_therabox_items(k, items_db, therabox_ids or set())
                avail_kits.append({
                    "sku": k["sku"],
                    "qty": k["qty"],
                    "cost": k.get("kit_cost", 0),
                    "weight": k.get("weight_lbs", 0),
                    "cost_status": cost_chk["status"],
                    "cost_message": cost_chk["message"],
                    "therabox_items": tb_items_in_kit,
                    "size_code": k.get("size_code", 1),
                })

        # Count international vs domestic in this trimester
        t_international = sum(1 for c in t_customers if c.get("is_international", False))
        t_domestic = len(t_customers) - t_international

        report["trimesters"][t_label] = {
            "trimester_num": t,
            "total_customers": len(t_customers),
            "can_use_existing": len(can_use),
            "needs_new_curation": len(needs_new),
            "customer_names_existing": [c["customer"] for c in can_use],
            "customer_names_new": [c["customer"] for c in needs_new],
            "do_not_use_items": sorted(list(blocked_items)),
            "available_kits": avail_kits,
            "total_inventory": sum(k["qty"] for k in kits if k["trimester"] == t and not k.get("is_welcome")),
            "build_instructions": build_instructions,
            "international_count": t_international,
            "domestic_count": t_domestic,
        }

    return report


# ═══════════════════════════════════════════
# STEP 7: Google Sheets Export
# Generates CSV in the format matching Ting's monthly kit building sheets
# ═══════════════════════════════════════════
def generate_sheets_export(customers, kits, items_db, ship_date=None,
                           alternatives=None, size_code_map=None,
                           therabox_ids=None, bonus_gifts=None,
                           cost_min=10.0, cost_max=11.0,
                           cancelled_orders=None):
    """Generate a Google Sheets-compatible CSV with all the columns Ting uses."""
    if ship_date is None:
        ship_date = date.today()
    if therabox_ids is None:
        therabox_ids = set()
    if bonus_gifts is None:
        bonus_gifts = {}

    report = generate_monthly_report(
        customers, kits, items_db, ship_date,
        alternatives=alternatives, size_code_map=size_code_map,
        therabox_ids=therabox_ids, bonus_gifts=bonus_gifts,
        cost_min=cost_min, cost_max=cost_max,
        cancelled_orders=cancelled_orders,
    )

    buf = io.StringIO()
    w = csv.writer(buf)

    # ── HEADER ──
    w.writerow(["OBB Monthly Kit Building — Google Sheets Export"])
    w.writerow(["Ship Date", report["ship_date_display"]])
    w.writerow(["Generated", date.today().isoformat()])
    w.writerow([])

    # ── SUMMARY ──
    w.writerow(["SUMMARY"])
    w.writerow(["Active Customers", report["total_customers"]])
    w.writerow(["Can Use Existing Kits", report["total_existing"]])
    w.writerow(["Need New Curation", report["total_new_curation"]])
    w.writerow(["Cancelled", report["cancelled_count"]])
    w.writerow(["Incomplete Data", report["incomplete_count"]])
    w.writerow(["International", report["international_count"]])
    w.writerow(["Domestic", report["domestic_count"]])
    w.writerow(["Cost Target", f"${cost_min:.2f}–${cost_max:.2f}"])
    w.writerow([])

    # ── CANCELLED CUSTOMERS ──
    if report["cancelled_names"]:
        w.writerow(["CANCELLED SUBSCRIPTIONS"])
        for name in report["cancelled_names"]:
            w.writerow([name])
        w.writerow([])

    # ── INCOMPLETE DATA ──
    if report["incomplete_names"]:
        w.writerow(["INCOMPLETE DATA — NEEDS FOLLOW-UP"])
        for name in report["incomplete_names"]:
            w.writerow([name])
        w.writerow([])

    # ── PER-CUSTOMER ASSIGNMENT (main operational sheet) ──
    w.writerow(["CUSTOMER ASSIGNMENTS"])
    w.writerow([
        "Customer", "Email", "Platform", "Trimester", "Kit Assigned",
        "Confidence", "Batch Label", "Size", "Country", "Status",
        "Bonus Gift", "TheraBox Items", "Cost", "Cost Status"
    ])

    for c in customers:
        val = validate_customer(c)
        if val["is_cancelled"]:
            w.writerow([
                c["name"], c["email"], c["platform"], "—", "—",
                "—", "—", c.get("size", "—"), val["country"], "CANCELLED",
                "—", "—", "—", "—"
            ])
            continue
        if val["is_incomplete"]:
            w.writerow([
                c["name"], c["email"], c["platform"], "—", "—",
                "—", "—", c.get("size", "—"), val["country"], "INCOMPLETE",
                "—", "—", "—", "—"
            ])
            continue

        result = assign_kit(c, kits, items_db,
                            alternatives=alternatives,
                            size_code_map=size_code_map,
                            therabox_ids=therabox_ids,
                            bonus_gifts=bonus_gifts,
                            cost_min=cost_min, cost_max=cost_max)
        top = result["decisions"][0] if result["decisions"] else None
        bonus = get_bonus_gift(c, bonus_gifts)

        if top and top["confidence_val"] >= 0.5:
            w.writerow([
                c["name"], c["email"], c["platform"],
                result["trimester_label"],
                top["kit_sku"], top["confidence"], top["batch_name"],
                c.get("size", "—"), val["country"],
                "INTERNATIONAL" if val["is_international"] else "DOMESTIC",
                bonus["name"] if bonus else "—",
                " / ".join(top.get("therabox_items", [])) or "None",
                f"${top['kit_cost']:.2f}",
                top["cost_check"]["status"].upper(),
            ])
        else:
            w.writerow([
                c["name"], c["email"], c["platform"],
                result["trimester_label"],
                "NEEDS CURATION", "—", "—",
                c.get("size", "—"), val["country"],
                "INTERNATIONAL" if val["is_international"] else "DOMESTIC",
                bonus["name"] if bonus else "—",
                "—", "—", "—"
            ])

    w.writerow([])

    # ── PER-TRIMESTER BREAKDOWN ──
    for t_label, data in report["trimesters"].items():
        w.writerow([f"=== {t_label} ==="])
        w.writerow(["Customers", data["total_customers"],
                     "Domestic", data.get("domestic_count", 0),
                     "International", data.get("international_count", 0)])
        w.writerow(["Pre-built OK", data["can_use_existing"],
                     "Need Curation", data["needs_new_curation"]])
        w.writerow([])

        # Kit inventory with cost flags
        w.writerow(["KIT INVENTORY"])
        w.writerow(["SKU", "Qty", "Cost", "Cost Status", "Size Code", "TheraBox Items"])
        for kit in data["available_kits"]:
            w.writerow([
                kit["sku"], kit["qty"],
                f"${kit['cost']:.2f}", kit["cost_status"].upper(),
                f"Size {kit['size_code']}",
                " / ".join(kit.get("therabox_items", [])) or "None",
            ])
        w.writerow([])

        # DO NOT USE
        if data["do_not_use_items"]:
            w.writerow(["DO NOT USE"])
            for item in data["do_not_use_items"]:
                w.writerow([item])
            w.writerow([])

    buf.seek(0)
    return buf.getvalue()


# ═══════════════════════════════════════════
# STEP 8: Multi-Month Forward Curation Planner
# Projects 6 months ahead — shows trimester shifts, blocked items,
# and kit availability per month so Ting can plan curation in advance.
# ═══════════════════════════════════════════
def generate_forward_plan(customers, kits, items_db, months_ahead=6,
                          start_date=None, alternatives=None,
                          size_code_map=None, therabox_ids=None,
                          bonus_gifts=None, cost_min=10.0, cost_max=11.0):
    """Generate a 6-month forward curation projection."""
    if start_date is None:
        start_date = date.today()
    if alternatives is None:
        alternatives = {}
    if therabox_ids is None:
        therabox_ids = set()

    # Only active customers with due dates
    active = [c for c in customers
              if c.get("status", "active") == "active"
              and c.get("due_date", "").strip()]

    months = []
    for m in range(months_ahead):
        # Calculate the ship date for this future month (roughly 1st of each month)
        future_date = date(start_date.year, start_date.month, 1)
        # Advance by m months
        month_val = future_date.month + m
        year_val = future_date.year + (month_val - 1) // 12
        month_val = ((month_val - 1) % 12) + 1
        ship_date = date(year_val, month_val, 15)  # ship mid-month

        month_label = ship_date.strftime("%B %Y")

        # Group customers by trimester for this month
        trimester_groups = {1: [], 2: [], 3: [], 4: []}
        for c in active:
            t = calculate_trimester(c["due_date"], ship_date)
            trimester_groups[t].append(c)

        # For each trimester, calculate blocked items and kit availability
        trimester_data = {}
        for t_num in [1, 2, 3, 4]:
            t_customers = trimester_groups[t_num]
            if not t_customers:
                continue

            # Collect all blocked items across all customers in this trimester
            all_blocked_items = set()
            all_blocked_ids = set()
            customers_needing_curation = 0
            customers_ok = 0

            customer_details = []
            for c in t_customers:
                received_ids = set()
                received_names = set()
                for h in c.get("history", []):
                    pk = next((k for k in kits if k["sku"] == h["kit_sku"]), None)
                    if pk:
                        received_ids.update(pk["items"])
                        received_names.update(pk["item_names"])

                # Expand with alternatives
                expanded_ids = set(received_ids)
                for rid in received_ids:
                    alts = alternatives.get(rid, [])
                    expanded_ids.update(alts)

                all_blocked_ids.update(expanded_ids)
                all_blocked_items.update(received_names)

                # Check if any kit works for this customer
                is_new = len(c.get("history", [])) == 0
                has_valid_kit = False
                for kit in kits:
                    if kit["trimester"] != t_num:
                        continue
                    if is_new and not kit.get("is_welcome"):
                        continue
                    if not is_new and kit.get("is_welcome"):
                        continue
                    if kit["qty"] <= 0:
                        continue
                    kit_item_ids = set(kit["items"])
                    overlap = kit_item_ids & expanded_ids
                    if len(overlap) == 0:
                        has_valid_kit = True
                        break

                if has_valid_kit:
                    customers_ok += 1
                else:
                    customers_needing_curation += 1

                customer_details.append({
                    "name": c["name"],
                    "platform": c["platform"],
                    "kits_received": len(c.get("history", [])),
                    "items_blocked": len(received_ids),
                    "has_valid_kit": has_valid_kit,
                    "is_new": is_new,
                })

            # Available items for new kits (NOT blocked by ANY customer in this trimester)
            available_for_new_kit = [
                i for i in items_db if i["id"] not in all_blocked_ids
            ]

            # Available kits for this trimester
            avail_kits = []
            for k in kits:
                if k["trimester"] == t_num and k["qty"] > 0:
                    avail_kits.append({
                        "sku": k["sku"],
                        "qty": k["qty"],
                        "is_welcome": k.get("is_welcome", False),
                        "cost": k.get("kit_cost", 0),
                        "items_count": len(k["items"]),
                    })

            trimester_data[t_num] = {
                "label": TRIMESTER_LABELS[t_num],
                "customer_count": len(t_customers),
                "customers_ok": customers_ok,
                "needs_curation": customers_needing_curation,
                "blocked_items_count": len(all_blocked_items),
                "blocked_items": sorted(list(all_blocked_items)),
                "available_items_count": len(available_for_new_kit),
                "available_items": available_for_new_kit,
                "available_kits": avail_kits,
                "total_kit_inventory": sum(k["qty"] for k in avail_kits),
                "customer_details": sorted(customer_details, key=lambda x: x["name"]),
            }

        months.append({
            "month_label": month_label,
            "ship_date": ship_date.isoformat(),
            "trimester_data": trimester_data,
            "total_customers": len(active),
            "total_needing_curation": sum(
                d["needs_curation"] for d in trimester_data.values()
            ),
        })

    return {
        "months": months,
        "total_active": len(active),
        "months_ahead": months_ahead,
        "generated_at": date.today().isoformat(),
    }
