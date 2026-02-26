"""
OBB Curation Engine — Prototype Simulation Server
Full-featured prototype: webhook simulation, kit management, CSV export,
activity logging, monthly reports, and customer profile analysis.

Webhooks from Shopify/Cratejoy are simulated via form submission and
button clicks. Everything else uses the real engine logic.
"""

from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse, StreamingResponse
from fastapi.templating import Jinja2Templates
from datetime import date, datetime
from pathlib import Path
import json, csv, io, re

from seed_data import (
    ITEMS, KITS, CUSTOMERS, SIZE_MAP, SIZE_CODE_MAP,
    THERABOX_ITEM_IDS, ALTERNATIVES, BONUS_GIFTS,
    CANCELLED_ORDERS, KIT_COST_MIN, KIT_COST_MAX,
)
from engine import (
    calculate_trimester,
    assign_kit,
    generate_monthly_report,
    generate_sheets_export,
    generate_forward_plan,
    build_webhook_payload,
    generate_batch_name,
    get_sku_priority,
    validate_customer,
    check_cost_constraint,
    TRIMESTER_LABELS,
)

app = FastAPI(title="OBB Curation Engine — Prototype")
_BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(_BASE_DIR / "templates"))

# ───────── In-memory state (resets on restart) ─────────
processed_orders: list[dict] = []
confirmed_decisions: list[dict] = []   # ← NEW: tracks every confirmed kit assignment
activity_log: list[dict] = []
_next_customer_id = 100
_flash_message: str | None = None   # one-shot toast


def _pop_flash() -> str | None:
    global _flash_message
    msg = _flash_message
    _flash_message = None
    return msg


def _set_flash(msg: str):
    global _flash_message
    _flash_message = msg


def _log(type_: str, summary: str, detail: str = "", result: str = "success"):
    activity_log.append({
        "type": type_,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "summary": summary,
        "detail": detail,
        "result": result,
    })


# ───────── Helpers ─────────
_item_lookup = {i["id"]: i for i in ITEMS}


def _dashboard_stats():
    """Compute all the KPI numbers dashboard.html needs."""
    total_units = sum(k["qty"] for k in KITS)

    shopify = [c for c in CUSTOMERS if c["platform"] == "shopify"]
    cratejoy = [c for c in CUSTOMERS if c["platform"] == "cratejoy"]

    shopify_new = sum(1 for c in shopify if len(c["history"]) == 0)
    cratejoy_new = sum(1 for c in cratejoy if len(c["history"]) == 0)

    # Cross-platform: customers whose history includes entries from a different platform
    cross = 0
    for c in CUSTOMERS:
        plats = {c["platform"]}
        for h in c["history"]:
            plats.add(h.get("platform", c["platform"]))
        if len(plats) > 1:
            cross += 1

    low_stock = sorted(
        [k for k in KITS if k["qty"] <= 15],
        key=lambda k: k["qty"],
    )

    return {
        "total_units": total_units,
        "shopify_count": len(shopify),
        "shopify_new": shopify_new,
        "shopify_renewal": len(shopify) - shopify_new,
        "cratejoy_count": len(cratejoy),
        "cratejoy_new": cratejoy_new,
        "cratejoy_renewal": len(cratejoy) - cratejoy_new,
        "cross_platform_count": cross,
        "low_stock_kits": low_stock,
    }


def _sorted_kits():
    return sorted(
        [{**k, "priority": get_sku_priority(k["sku"])} for k in KITS],
        key=lambda x: x["priority"],
    )


def _display_customers():
    out = []
    for c in CUSTOMERS:
        val = validate_customer(c)
        t = calculate_trimester(c["due_date"]) if val["has_due_date"] else None
        hist_kits = len(c["history"])
        hist_items = 0
        for h in c["history"]:
            kit = next((k for k in KITS if k["sku"] == h["kit_sku"]), None)
            if kit:
                hist_items += len(kit["items"])
        out.append({
            **c,
            "trimester": t,
            "trimester_label": TRIMESTER_LABELS.get(t, "Unknown") if t else "Unknown",
            "due_date_str": c["due_date"] if c["due_date"] else "—",
            "items_received": hist_items,
            "kits_received": hist_kits,
            "is_new": hist_kits == 0,
            "size_label": SIZE_MAP.get(c.get("size", ""), c.get("size", "")) or "—",
            "status": c.get("status", "active"),
            "validation": val,
            "is_international": val["is_international"],
            "country": val["country"],
        })
    return out


def parse_sku_simple(sku):
    sku_upper = sku.upper().replace(" ", "").replace("-", "")
    match = re.match(r"^([A-Z]+)(\d+)$", sku_upper)
    if match:
        return {"prefix": match.group(1), "digits": match.group(2)}
    return {"prefix": sku_upper, "digits": ""}


def _engine_kwargs():
    """Common kwargs passed to engine functions."""
    return {
        "alternatives": ALTERNATIVES,
        "size_code_map": SIZE_CODE_MAP,
        "therabox_ids": THERABOX_ITEM_IDS,
        "bonus_gifts": BONUS_GIFTS,
        "cost_min": KIT_COST_MIN,
        "cost_max": KIT_COST_MAX,
    }


# ═══════════════════════════════════════════════════════
#  ROUTES
# ═══════════════════════════════════════════════════════

# ─── Dashboard ───
@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    stats = _dashboard_stats()
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "active_page": "dashboard",
        "flash_message": _pop_flash(),
        "customers": _display_customers(),
        "kits": _sorted_kits(),
        "processed_orders": processed_orders,
        "confirmed_count": len(confirmed_decisions),
        "today": date.today().isoformat(),
        **stats,
    })


# ─── Simulate existing customer ───
@app.get("/simulate/{customer_id}", response_class=HTMLResponse)
async def simulate_order(request: Request, customer_id: int):
    customer = next((c for c in CUSTOMERS if c["id"] == customer_id), None)
    if not customer:
        return HTMLResponse("Customer not found", status_code=404)

    result = assign_kit(customer, KITS, ITEMS, **_engine_kwargs())
    top = result["decisions"][0] if result["decisions"] else None

    order_entry = {
        "customer": result["customer"],
        "platform": result["platform"],
        "trimester": result["trimester_label"],
        "decision": top["kit_sku"] if top and top["confidence_val"] >= 0.5 else "NEEDS CURATION",
        "confidence": top["confidence"] if top else "N/A",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "is_new": result["is_new_customer"],
        "batch_name": top["batch_name"] if top and top["confidence_val"] >= 0.5 else "—",
    }
    processed_orders.append(order_entry)

    _log(
        "order_processed",
        f"{result['customer']} — {result['platform']}",
        f"{result['trimester_label']} | {'New' if result['is_new_customer'] else 'Renewal'} | → {order_entry['decision']}",
        "success" if order_entry["decision"] != "NEEDS CURATION" else "needs_curation",
    )

    return templates.TemplateResponse("decision.html", {
        "request": request,
        "active_page": "dashboard",
        "flash_message": None,
        "result": result,
        "decisions": result["decisions"],
        "customer_id": customer_id,
        "webhook_payload": result.get("webhook_payload", "{}"),
    })


# ─── Simulate new customer ───
@app.post("/simulate-new", response_class=HTMLResponse)
async def simulate_new_order(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    due_date: str = Form(...),
    size: str = Form("med"),
    platform: str = Form("shopify"),
    wants_dad_items: str = Form("no"),
    baby_gender: str = Form("unknown"),
):
    global _next_customer_id
    _next_customer_id += 1

    new_customer = {
        "id": _next_customer_id,
        "name": name,
        "email": email,
        "order_number": f"#{'OBB' if platform == 'shopify' else 'CJ'}-{_next_customer_id}",
        "platform": platform,
        "sub_plan": "OBB-SUBPLAN-1",
        "due_date": due_date,
        "size": size,
        "wants_dad_items": wants_dad_items == "yes",
        "baby_gender": baby_gender,
        "shipping_city": "—",
        "shipping_state": "—",
        "shipping_zip": "—",
        "shipping_country": "United States",
        "status": "active",
        "history": [],
    }
    CUSTOMERS.append(new_customer)

    result = assign_kit(new_customer, KITS, ITEMS, **_engine_kwargs())
    top = result["decisions"][0] if result["decisions"] else None

    order_entry = {
        "customer": result["customer"],
        "platform": result["platform"],
        "trimester": result["trimester_label"],
        "decision": top["kit_sku"] if top and top["confidence_val"] >= 0.5 else "NEEDS CURATION",
        "confidence": top["confidence"] if top else "N/A",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "is_new": True,
        "batch_name": top["batch_name"] if top and top["confidence_val"] >= 0.5 else "—",
    }
    processed_orders.append(order_entry)

    _log(
        "order_processed",
        f"{name} — {platform} (new customer)",
        f"{result['trimester_label']} | New | → {order_entry['decision']}",
        "success" if order_entry["decision"] != "NEEDS CURATION" else "needs_curation",
    )

    return templates.TemplateResponse("decision.html", {
        "request": request,
        "active_page": "dashboard",
        "flash_message": None,
        "result": result,
        "decisions": result["decisions"],
        "customer_id": new_customer["id"],
        "webhook_payload": result.get("webhook_payload", "{}"),
    })


# ─── Confirm Assignment (THE MEMORY LOOP) ───
@app.post("/confirm/{customer_id}")
async def confirm_assignment(customer_id: int, kit_sku: str = Form(...)):
    """
    When Ting clicks 'Confirm' on a kit option:
      1. Add kit to customer's history  (memory)
      2. Decrement kit inventory         (stock tracking)
      3. Record confirmed decision       (audit trail)
      4. Log to activity log             (visibility)
    Next 'Simulate' for this customer will see the NEW history and give
    a DIFFERENT suggestion — the feedback loop is closed.
    """
    customer = next((c for c in CUSTOMERS if c["id"] == customer_id), None)
    if not customer:
        _set_flash(f"⚠️ Customer #{customer_id} not found")
        return RedirectResponse(url="/", status_code=303)

    kit = next((k for k in KITS if k["sku"].upper() == kit_sku.upper()), None)
    if not kit:
        _set_flash(f"⚠️ Kit {kit_sku} not found in inventory")
        return RedirectResponse(url=f"/customer/{customer_id}", status_code=303)

    if kit["qty"] <= 0:
        _set_flash(f"⚠️ Kit {kit_sku} is out of stock (0 units)")
        return RedirectResponse(url=f"/customer/{customer_id}", status_code=303)

    # 1. Add to customer history (blocks future duplicate items)
    history_entry = {
        "kit_sku": kit["sku"],
        "date": date.today().isoformat(),
        "platform": customer["platform"],
    }
    customer["history"].append(history_entry)

    # 2. Decrement inventory
    kit["qty"] -= 1

    # 3. Record confirmed decision with full context
    val = validate_customer(customer)
    t = calculate_trimester(customer["due_date"]) if val["has_due_date"] else None
    decision_record = {
        "id": len(confirmed_decisions) + 1,
        "customer_id": customer_id,
        "customer_name": customer["name"],
        "customer_email": customer["email"],
        "platform": customer["platform"],
        "kit_sku": kit["sku"],
        "trimester": TRIMESTER_LABELS.get(t, "Unknown") if t else "Unknown",
        "confirmed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "kit_items": kit.get("item_names", []),
        "kit_cost": kit.get("kit_cost", 0),
        "history_count": len(customer["history"]),
        "remaining_stock": kit["qty"],
        "status": "confirmed",
    }
    confirmed_decisions.append(decision_record)

    # 4. Activity log
    _log(
        "assignment_confirmed",
        f"✅ {customer['name']} → {kit['sku']} confirmed",
        f"History now: {len(customer['history'])} kits | "
        f"Stock: {kit['qty']} remaining | Platform: {customer['platform']}",
        "confirmed",
    )

    _set_flash(
        f"✅ Confirmed: {kit['sku']} → {customer['name']}  ·  "
        f"History: {len(customer['history'])} kits  ·  "
        f"Stock: {kit['qty']} left"
    )
    return RedirectResponse(url=f"/customer/{customer_id}", status_code=303)


# ─── Reject / Override Assignment ───
@app.post("/reject/{customer_id}")
async def reject_assignment(customer_id: int, kit_sku: str = Form(...), reason: str = Form("team_override")):
    """Record that a kit suggestion was rejected (for audit trail)."""
    customer = next((c for c in CUSTOMERS if c["id"] == customer_id), None)
    if not customer:
        _set_flash(f"⚠️ Customer #{customer_id} not found")
        return RedirectResponse(url="/", status_code=303)

    confirmed_decisions.append({
        "id": len(confirmed_decisions) + 1,
        "customer_id": customer_id,
        "customer_name": customer["name"],
        "customer_email": customer["email"],
        "platform": customer["platform"],
        "kit_sku": kit_sku,
        "trimester": "—",
        "confirmed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "kit_items": [],
        "kit_cost": 0,
        "history_count": len(customer["history"]),
        "remaining_stock": 0,
        "status": f"rejected ({reason})",
    })
    _log("assignment_rejected", f"❌ {customer['name']} — {kit_sku} rejected", f"Reason: {reason}", "rejected")
    _set_flash(f"❌ {kit_sku} rejected for {customer['name']} — pick another option above")
    return RedirectResponse(url=f"/simulate/{customer_id}", status_code=303)


# ─── Customer Edit ───
@app.post("/customer/{customer_id}/edit")
async def edit_customer(
    customer_id: int,
    due_date: str = Form(None),
    size: str = Form(None),
    platform: str = Form(None),
    wants_dad_items: str = Form(None),
    baby_gender: str = Form(None),
    shipping_country: str = Form(None),
):
    """Edit customer fields — fixes Irene's missing due date, size changes, etc."""
    customer = next((c for c in CUSTOMERS if c["id"] == customer_id), None)
    if not customer:
        _set_flash(f"⚠️ Customer #{customer_id} not found")
        return RedirectResponse(url="/", status_code=303)

    changes = []
    if due_date and due_date.strip():
        old = customer.get("due_date", "—")
        customer["due_date"] = due_date.strip()
        changes.append(f"due_date: {old} → {due_date.strip()}")
    if size and size.strip():
        old = customer.get("size", "—")
        customer["size"] = size.strip()
        changes.append(f"size: {old} → {size.strip()}")
    if platform and platform.strip():
        old = customer.get("platform", "—")
        customer["platform"] = platform.strip()
        changes.append(f"platform: {old} → {platform.strip()}")
    if wants_dad_items is not None:
        customer["wants_dad_items"] = wants_dad_items == "yes"
    if baby_gender and baby_gender.strip():
        customer["baby_gender"] = baby_gender.strip()
    if shipping_country and shipping_country.strip():
        customer["shipping_country"] = shipping_country.strip()

    # If customer was 'incomplete' and now has a due_date, mark active
    if customer.get("status") == "incomplete" and customer.get("due_date"):
        customer["status"] = "active"
        changes.append("status: incomplete → active")

    _log("customer_edited", f"✏️ {customer['name']} profile updated",
         " | ".join(changes) if changes else "No changes", "success")
    _set_flash(f"✏️ {customer['name']} updated — {', '.join(changes)}" if changes else f"No changes to {customer['name']}")
    return RedirectResponse(url=f"/customer/{customer_id}", status_code=303)


# ─── Batch Process All Active Customers ───
@app.get("/batch", response_class=HTMLResponse)
async def batch_page(request: Request):
    """Show all eligible customers for batch processing (monthly renewals)."""
    eligible = []
    for c in CUSTOMERS:
        if c.get("status") in ("cancelled", "incomplete"):
            continue
        val = validate_customer(c)
        t = calculate_trimester(c["due_date"]) if val["has_due_date"] else None
        eligible.append({
            **c,
            "trimester_label": TRIMESTER_LABELS.get(t, "Unknown") if t else "Unknown",
            "kits_received": len(c["history"]),
            "is_new": len(c["history"]) == 0,
            "validation": val,
        })
    return templates.TemplateResponse("batch.html", {
        "request": request,
        "active_page": "batch",
        "flash_message": _pop_flash(),
        "customers": eligible,
    })


@app.post("/batch-process", response_class=HTMLResponse)
async def batch_process(request: Request):
    """
    Process ALL active customers at once — this is what Ting does monthly.
    For each eligible customer:
      1. Run assign_kit to get recommendations
      2. Auto-confirm the top recommendation (if confidence >= 50%)
      3. Update history + decrement inventory
      4. Collect results for review
    """
    results = []
    auto_confirmed = 0
    needs_review = 0

    for c in CUSTOMERS:
        if c.get("status") in ("cancelled", "incomplete"):
            continue

        val = validate_customer(c)
        if not val["has_due_date"]:
            continue

        result = assign_kit(c, KITS, ITEMS, **_engine_kwargs())
        top = result["decisions"][0] if result["decisions"] else None

        entry = {
            "customer_id": c["id"],
            "customer_name": c["name"],
            "platform": c["platform"],
            "trimester": result["trimester_label"],
            "is_new": result["is_new_customer"],
            "needs_curation": result.get("needs_new_curation", False),
            "top_kit": None,
            "confidence": None,
            "auto_confirmed": False,
            "decisions_count": len(result["decisions"]),
        }

        if top and top["confidence_val"] >= 0.5:
            kit = next((k for k in KITS if k["sku"] == top["kit_sku"]), None)
            if kit and kit["qty"] > 0:
                # Auto-confirm: update history + inventory
                c["history"].append({
                    "kit_sku": kit["sku"],
                    "date": date.today().isoformat(),
                    "platform": c["platform"],
                })
                kit["qty"] -= 1

                t_val = calculate_trimester(c["due_date"]) if val["has_due_date"] else None
                confirmed_decisions.append({
                    "id": len(confirmed_decisions) + 1,
                    "customer_id": c["id"],
                    "customer_name": c["name"],
                    "customer_email": c["email"],
                    "platform": c["platform"],
                    "kit_sku": kit["sku"],
                    "trimester": TRIMESTER_LABELS.get(t_val, "Unknown") if t_val else "Unknown",
                    "confirmed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "kit_items": kit.get("item_names", []),
                    "kit_cost": kit.get("kit_cost", 0),
                    "history_count": len(c["history"]),
                    "remaining_stock": kit["qty"],
                    "status": "auto-confirmed (batch)",
                })

                entry["top_kit"] = kit["sku"]
                entry["confidence"] = top["confidence"]
                entry["auto_confirmed"] = True
                auto_confirmed += 1

                processed_orders.append({
                    "customer": c["name"],
                    "platform": c["platform"],
                    "trimester": result["trimester_label"],
                    "decision": kit["sku"],
                    "confidence": top["confidence"],
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "is_new": result["is_new_customer"],
                    "batch_name": top.get("batch_name", "—"),
                })
            else:
                entry["top_kit"] = top["kit_sku"] if top else "—"
                entry["confidence"] = top["confidence"] if top else "N/A"
                needs_review += 1
        else:
            entry["top_kit"] = top["kit_sku"] if top else "—"
            entry["confidence"] = top["confidence"] if top else "N/A"
            needs_review += 1

        results.append(entry)

    _log(
        "batch_process",
        f"🔄 Batch processed {len(results)} customers",
        f"Auto-confirmed: {auto_confirmed} | Needs review: {needs_review}",
        "success",
    )
    _set_flash(f"🔄 Batch complete: {auto_confirmed} confirmed, {needs_review} need review")

    return templates.TemplateResponse("batch.html", {
        "request": request,
        "active_page": "batch",
        "flash_message": _pop_flash(),
        "customers": [],
        "results": results,
        "auto_confirmed": auto_confirmed,
        "needs_review": needs_review,
        "batch_done": True,
    })


# ─── Decision History ───
@app.get("/decisions", response_class=HTMLResponse)
async def decisions_page(request: Request):
    confirmed_count = sum(1 for d in confirmed_decisions if "confirmed" in d["status"])
    rejected_count = sum(1 for d in confirmed_decisions if "rejected" in d["status"])
    unique_customers = len({d["customer_id"] for d in confirmed_decisions})
    return templates.TemplateResponse("decisions.html", {
        "request": request,
        "active_page": "decisions",
        "flash_message": _pop_flash(),
        "decisions": confirmed_decisions,
        "confirmed_count": confirmed_count,
        "rejected_count": rejected_count,
        "unique_customers": unique_customers,
    })


# ─── Decisions CSV Export ───
@app.get("/decisions/export")
async def decisions_export():
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["ID", "Customer", "Email", "Platform", "Kit SKU", "Trimester",
                 "Confirmed At", "Items", "Cost", "History #", "Stock Left", "Status"])
    for d in confirmed_decisions:
        w.writerow([
            d["id"], d["customer_name"], d["customer_email"], d["platform"],
            d["kit_sku"], d["trimester"], d["confirmed_at"],
            " · ".join(d["kit_items"]), f"${d['kit_cost']}",
            d["history_count"], d["remaining_stock"], d["status"],
        ])
    buf.seek(0)
    filename = f"OBB_Decisions_{date.today().strftime('%Y%m%d')}.csv"
    _log("decisions_exported", "Decision history exported as CSV", f"{len(confirmed_decisions)} records", "exported")
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


# ─── Customer Detail ───
@app.get("/customer/{customer_id}", response_class=HTMLResponse)
async def customer_detail(request: Request, customer_id: int):
    customer = next((c for c in CUSTOMERS if c["id"] == customer_id), None)
    if not customer:
        return HTMLResponse("Customer not found", status_code=404)

    val = validate_customer(customer)
    t = calculate_trimester(customer["due_date"]) if val["has_due_date"] else None

    received_items = []
    seen_ids: set[int] = set()
    for h in customer["history"]:
        kit = next((k for k in KITS if k["sku"] == h["kit_sku"]), None)
        if kit:
            for tid in kit["items"]:
                if tid not in seen_ids:
                    item = next((i for i in ITEMS if i["id"] == tid), None)
                    if item:
                        received_items.append(item)
                        seen_ids.add(tid)

    # Expand blocked IDs with alternatives
    blocked_ids = set(seen_ids)
    for rid in seen_ids:
        alts = ALTERNATIVES.get(rid, [])
        blocked_ids.update(alts)

    # Available items = everything NOT blocked
    available_items = [i for i in ITEMS if i["id"] not in blocked_ids]

    received_names = {i["name"] for i in received_items}
    is_new = len(customer["history"]) == 0
    available_kits = [
        k for k in KITS
        if t is not None and k["trimester"] == t
        and (k.get("is_welcome") if is_new else not k.get("is_welcome"))
        and k["qty"] > 0
    ]

    kit_analysis = []
    for k in available_kits:
        overlap = [name for name in k["item_names"] if name in received_names]
        parsed = parse_sku_simple(k["sku"])
        kit_analysis.append({
            "sku": k["sku"],
            "is_valid": len(overlap) == 0,
            "overlap_count": len(overlap),
            "overlap_names": overlap,
            "unique_count": len(k["items"]) - len(overlap),
            "total_items": len(k["items"]),
            "quantity": k["qty"],
            "batch_group": parsed["prefix"],
            "priority": get_sku_priority(k["sku"]),
            "kit_cost": k.get("kit_cost", 0),
            "weight": k.get("weight_lbs", 0),
        })
    kit_analysis.sort(key=lambda x: (not x["is_valid"], x["priority"]))

    months_subscribed = len(customer["history"])
    platforms_used = {h.get("platform", customer["platform"]) for h in customer["history"]}
    platforms_used.add(customer["platform"])
    is_cross_platform = len(platforms_used) > 1

    return templates.TemplateResponse("customer.html", {
        "request": request,
        "active_page": "dashboard",
        "flash_message": None,
        "customer": customer,
        "trimester_label": TRIMESTER_LABELS.get(t, "Unknown") if t else "Unknown",
        "received_items": received_items,
        "available_items": available_items,
        "received_kits": customer["history"],
        "kit_analysis": kit_analysis,
        "months_subscribed": months_subscribed,
        "is_cross_platform": is_cross_platform,
        "platforms_used": list(platforms_used),
        "size_label": SIZE_MAP.get(customer.get("size", ""), customer.get("size", "")) or "—",
        "validation": val,
    })


# ─── Monthly Report ───
@app.get("/report", response_class=HTMLResponse)
async def monthly_report(request: Request):
    report = generate_monthly_report(CUSTOMERS, KITS, ITEMS, **_engine_kwargs(),
                                     cancelled_orders=CANCELLED_ORDERS)
    return templates.TemplateResponse("report.html", {
        "request": request,
        "active_page": "report",
        "flash_message": _pop_flash(),
        "report": report,
    })


# ─── Report CSV Export ───
@app.get("/report/export")
async def report_export():
    report = generate_monthly_report(CUSTOMERS, KITS, ITEMS, **_engine_kwargs(),
                                     cancelled_orders=CANCELLED_ORDERS)
    buf = io.StringIO()
    w = csv.writer(buf)

    w.writerow(["OBB Monthly Curation Report"])
    w.writerow(["Ship Date", report["ship_date_display"]])
    w.writerow(["Total Customers", report["total_customers"]])
    w.writerow(["Can Use Existing", report["total_existing"]])
    w.writerow(["Need New Curation", report["total_new_curation"]])
    w.writerow([])

    for t_label, data in report["trimesters"].items():
        w.writerow([f"=== {t_label} === ({data['total_customers']} customers)"])
        w.writerow(["Can use existing kits", data["can_use_existing"]])
        w.writerow(["Customers (existing)", ", ".join(data["customer_names_existing"]) or "—"])
        w.writerow(["Need new curation", data["needs_new_curation"]])
        w.writerow(["Customers (new curation)", ", ".join(data["customer_names_new"]) or "—"])
        w.writerow(["Total inventory", data["total_inventory"]])
        w.writerow([])

        # Build instructions
        w.writerow(["BUILD INSTRUCTIONS"])
        w.writerow(["Action", "Kit SKU", "Quantity", "In Stock", "Weight", "Batch (Shopify)", "Batch (Cratejoy)", "Note"])
        for instr in data["build_instructions"]:
            w.writerow([
                instr["action"],
                instr["kit_sku"],
                instr["quantity"],
                instr.get("in_stock", ""),
                instr.get("weight", ""),
                instr.get("batch_name_sf", ""),
                instr.get("batch_name_cj", ""),
                instr.get("note", ""),
            ])
        w.writerow([])

        # Available kits
        w.writerow(["AVAILABLE KITS"])
        w.writerow(["SKU", "Qty", "Cost", "Weight"])
        for kit in data["available_kits"]:
            w.writerow([kit["sku"], kit["qty"], f"${kit['cost']}", f"{kit['weight']} lbs"])
        w.writerow([])

        # DO NOT USE items
        w.writerow(["DO NOT USE ITEMS"])
        for item in data["do_not_use_items"]:
            w.writerow([item])
        w.writerow([])

    _log("report_exported", "Monthly report exported as CSV", "", "exported")
    buf.seek(0)
    filename = f"OBB_Report_{date.today().strftime('%Y%m%d')}.csv"
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


# ─── Orders Page ───
@app.get("/orders", response_class=HTMLResponse)
async def orders_page(request: Request):
    return templates.TemplateResponse("orders.html", {
        "request": request,
        "active_page": "orders",
        "flash_message": _pop_flash(),
        "processed_orders": processed_orders,
    })


# ─── Orders CSV Export ───
@app.get("/orders/export")
async def orders_export():
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["Date", "Customer", "Platform", "Type", "Trimester", "Kit Assigned", "Confidence", "Batch Label"])
    for o in processed_orders:
        w.writerow([
            o["timestamp"], o["customer"], o["platform"],
            "New" if o["is_new"] else "Renewal",
            o["trimester"], o["decision"], o["confidence"], o["batch_name"],
        ])
    _log("report_exported", "Processed orders exported as CSV", f"{len(processed_orders)} orders", "exported")
    buf.seek(0)
    filename = f"OBB_Orders_{date.today().strftime('%Y%m%d')}.csv"
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


# ─── Kit Manager ───
@app.get("/kits", response_class=HTMLResponse)
async def kits_page(request: Request):
    return templates.TemplateResponse("kits.html", {
        "request": request,
        "active_page": "kits",
        "flash_message": _pop_flash(),
        "kits": _sorted_kits(),
        "all_items": ITEMS,
    })


# ─── Add Kit ───
@app.post("/kits/add")
async def add_kit(
    request: Request,
    sku: str = Form(...),
    trimester: int = Form(...),
    is_welcome: str = Form("no"),
    qty: int = Form(50),
    weight: float = Form(3.0),
):
    form_data = await request.form()
    item_ids = [int(v) for v in form_data.getlist("items")]

    if len(item_ids) < 6 or len(item_ids) > 12:
        _set_flash(f"⚠️ Please select 6–12 items (you selected {len(item_ids)})")
        return RedirectResponse(url="/kits", status_code=303)

    # Check if SKU already exists
    if any(k["sku"].upper() == sku.upper() for k in KITS):
        _set_flash(f"⚠️ SKU {sku.upper()} already exists!")
        return RedirectResponse(url="/kits", status_code=303)

    new_kit = {
        "sku": sku.upper(),
        "trimester": trimester,
        "is_welcome": is_welcome == "yes",
        "qty": qty,
        "items": item_ids,
        "weight_lbs": weight,
        "item_names": [_item_lookup[tid]["name"] for tid in item_ids],
        "kit_cost": round(sum(_item_lookup[tid]["cost"] for tid in item_ids), 2),
    }
    KITS.append(new_kit)

    _log("kit_created", f"Kit {sku.upper()} created", f"T{trimester} | {'Welcome' if is_welcome == 'yes' else 'Monthly'} | {qty} units | {len(item_ids)} items", "success")
    _set_flash(f"✅ Kit {sku.upper()} created — {qty} units, {len(item_ids)} items")
    return RedirectResponse(url="/kits", status_code=303)


# ─── Restock Kit ───
@app.post("/kits/restock/{sku}")
async def restock_kit(sku: str, add_qty: int = Form(50)):
    kit = next((k for k in KITS if k["sku"].upper() == sku.upper()), None)
    if not kit:
        _set_flash(f"⚠️ Kit {sku} not found")
        return RedirectResponse(url="/kits", status_code=303)

    old_qty = kit["qty"]
    kit["qty"] += add_qty
    _log("kit_restocked", f"{sku} restocked +{add_qty}", f"{old_qty} → {kit['qty']} units", "success")
    _set_flash(f"✅ {sku} restocked: {old_qty} → {kit['qty']} (+{add_qty})")
    return RedirectResponse(url="/kits", status_code=303)


# ─── Activity Log ───
@app.get("/activity", response_class=HTMLResponse)
async def activity_page(request: Request):
    return templates.TemplateResponse("activity.html", {
        "request": request,
        "active_page": "activity",
        "flash_message": _pop_flash(),
        "activity_log": activity_log,
    })


# ─── Activity Export ───
@app.get("/activity/export")
async def activity_export():
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["Timestamp", "Type", "Summary", "Detail", "Result"])
    for e in activity_log:
        w.writerow([e["timestamp"], e["type"], e["summary"], e["detail"], e["result"]])
    buf.seek(0)
    filename = f"OBB_Activity_{date.today().strftime('%Y%m%d')}.csv"
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


# ─── 6-Month Forward Curation Planner ───
@app.get("/planner", response_class=HTMLResponse)
async def planner_page(request: Request):
    plan = generate_forward_plan(
        CUSTOMERS, KITS, ITEMS,
        months_ahead=6,
        alternatives=ALTERNATIVES,
        size_code_map=SIZE_CODE_MAP,
        therabox_ids=THERABOX_ITEM_IDS,
        bonus_gifts=BONUS_GIFTS,
        cost_min=KIT_COST_MIN,
        cost_max=KIT_COST_MAX,
    )
    return templates.TemplateResponse("planner.html", {
        "request": request,
        "active_page": "planner",
        "flash_message": _pop_flash(),
        "plan": plan,
    })


# ─── Settings ───
@app.get("/settings", response_class=HTMLResponse)
async def settings_page(request: Request):
    cancelled_count = sum(1 for c in CUSTOMERS if c.get("status") == "cancelled")
    incomplete_count = sum(1 for c in CUSTOMERS if c.get("status") == "incomplete")
    intl_count = sum(1 for c in CUSTOMERS if c.get("shipping_country", "United States") != "United States")
    return templates.TemplateResponse("settings.html", {
        "request": request,
        "active_page": "settings",
        "flash_message": _pop_flash(),
        "item_count": len(ITEMS),
        "kit_count": len(KITS),
        "customer_count": len(CUSTOMERS),
        "cancelled_count": cancelled_count,
        "incomplete_count": incomplete_count,
        "international_count": intl_count,
        "cost_min": KIT_COST_MIN,
        "cost_max": KIT_COST_MAX,
    })


# ─── Cancel Subscription ───
@app.post("/cancel/{customer_id}")
async def cancel_customer(customer_id: int):
    customer = next((c for c in CUSTOMERS if c["id"] == customer_id), None)
    if not customer:
        _set_flash(f"⚠️ Customer #{customer_id} not found")
        return RedirectResponse(url="/", status_code=303)

    customer["status"] = "cancelled"
    if customer["email"] not in CANCELLED_ORDERS:
        CANCELLED_ORDERS.append(customer["email"])

    _log("cancellation", f"{customer['name']} cancelled",
         f"Email: {customer['email']} | Platform: {customer['platform']}", "cancelled")
    _set_flash(f"🚫 {customer['name']} marked as cancelled")
    return RedirectResponse(url="/", status_code=303)


# ─── Reactivate Subscription ───
@app.post("/reactivate/{customer_id}")
async def reactivate_customer(customer_id: int):
    customer = next((c for c in CUSTOMERS if c["id"] == customer_id), None)
    if not customer:
        _set_flash(f"⚠️ Customer #{customer_id} not found")
        return RedirectResponse(url="/", status_code=303)

    customer["status"] = "active"
    if customer["email"] in CANCELLED_ORDERS:
        CANCELLED_ORDERS.remove(customer["email"])

    _log("reactivation", f"{customer['name']} reactivated",
         f"Email: {customer['email']}", "success")
    _set_flash(f"✅ {customer['name']} reactivated")
    return RedirectResponse(url="/", status_code=303)


# ─── Google Sheets Export ───
@app.get("/sheets-export")
async def sheets_export():
    csv_content = generate_sheets_export(
        CUSTOMERS, KITS, ITEMS, **_engine_kwargs(),
        cancelled_orders=CANCELLED_ORDERS,
    )
    _log("sheets_export", "Google Sheets export generated",
         f"{len(CUSTOMERS)} customers", "exported")
    filename = f"OBB_Sheets_{date.today().strftime('%Y%m%d')}.csv"
    return StreamingResponse(
        iter([csv_content]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
