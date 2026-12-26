"""The first run of the demo, with the form untouched, must return an approved plan."""
import re
from pathlib import Path

import pytest

import booking_inventory
import web_demo_server as demo

ROOT = Path(__file__).resolve().parent.parent


def form_defaults(page):
    html = (ROOT / page).read_text(encoding="utf-8")
    budget = int(re.search(r'id="budget"[^>]*value="(\d+)"', html).group(1))
    match_id = re.search(r'id="match"><option value="(\w+)"', html).group(1)
    priority = re.search(r'id="priority"><option value="(\w+)"', html).group(1)
    return budget, match_id, priority


@pytest.mark.parametrize("page", ["site/index.html", "demo.html"])
@pytest.mark.parametrize("origin", sorted({r["origin"] for r in demo.TRANSPORT_OPTIONS}))
def test_untouched_form_gets_an_approved_plan(page, origin, tmp_path, monkeypatch):
    monkeypatch.setattr(booking_inventory, "DB", str(tmp_path / "inventory.db"))
    booking_inventory.initialize_inventory(reset=True)
    budget, match_id, priority = form_defaults(page)
    result = demo.CoordinatorAgent().coordinate(
        {
            "fan_id": "TEST",
            "origin_city": origin,
            "budget_sar": budget,
            "preferred_match_ids": [match_id],
            "priority": priority,
        },
        selector=demo.DemoPlanSelector(),
    )
    approved = [
        m for m in result["message_log"]
        if (m.get("content") or {}).get("status") == "ACCEPTED_SIMULATION_NOT_RESERVED"
    ]
    assert approved, result.get("pending_reasons")
