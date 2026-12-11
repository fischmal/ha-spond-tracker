"""Protect the external export contract using the independent v0.17 review fixture."""

import json
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from homeassistant.helpers.json import JSONEncoder
from pytest_homeassistant_custom_component.common import MockConfigEntry

DOMAIN = "spond_tracker"
PATCH = "custom_components.spond_tracker.coordinator.spond_lib.Spond"


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    yield


def ev(eid, start, end, ids, accepted=(), declined=(), unanswered=(), **extra):
    names = {"P1": "Alice", "P2": "Bob", "P3": "Anna Maria", "P4": "Anna Lena"}
    return {
        "id": eid,
        "heading": f"Synthetic {eid}",
        "startTimestamp": start,
        "endTimestamp": end,
        "behalfOfIds": list(ids),
        "recipients": {
            "group": {
                "members": [
                    {"id": i, "firstName": names[i], "lastName": "Test"} for i in ids
                ]
            }
        },
        "responses": {
            "acceptedIds": list(accepted),
            "declinedIds": list(declined),
            "unansweredIds": list(unanswered),
        },
        **extra,
    }


LOC = {"feature": "Halle Nord", "address": "Musterweg 1", "latitude": 52.5, "longitude": 13.4}
EVENTS_1 = [
    ev(
        "A",
        "2026-12-11T16:00:00Z",
        "2026-12-11T17:30:00Z",
        ["P1", "P2"],
        accepted=["P1"],
        unanswered=["P2"],
        location=LOC,
        meetupTimestamp="2026-12-11T15:45:00Z",
        tasks={
            "assignedTasks": [
                {"id": "T1", "name": "Kiosk", "type": "ASSIGNED", "unanswered": ["P1"]},
                {"id": "T2", "name": "Kiosk", "type": "ASSIGNED", "accepted": ["P1"]},
            ],
            "openTasks": [
                {"id": "T3", "name": "Kuchen", "type": "OPEN", "limit": 3, "accepted": ["P2"]}
            ],
        },
    ),
    ev("B", "2026-12-12T10:00:00Z", "2026-12-12T12:00:00Z", ["P1"], declined=["P1"]),
    ev(
        "C",
        "2026-12-13T10:00:00Z",
        "2026-12-13T12:00:00Z",
        ["P1", "P2"],
        accepted=["P2"],
        cancelled=True,
    ),
    ev(
        "D",
        "2026-12-14T10:00:00Z",
        "2026-12-14T12:00:00Z",
        ["P3", "P4"],
        accepted=["P3"],
        declined=["P4"],
    ),
    ev(
        "E",
        "2026-12-15T10:00:00Z",
        "2026-12-15T12:00:00Z",
        ["P2"],
        unanswered=["P2"],
        location={"feature": "X", "latitude": 999, "longitude": 13.4},
    ),
]
EVENTS_2 = [
    dict(e, responses={"acceptedIds": [], "declinedIds": ["P1", "P2"]}) if e["id"] == "B" else e
    for e in EVENTS_1
    if e["id"] != "C"
]


def client(events):
    c = MagicMock()
    c.token = None
    c.get_events = AsyncMock(return_value=events)
    c.clientsession.close = AsyncMock()
    return c


async def test_golden_export(hass, freezer):
    freezer.move_to("2026-12-11T08:00:00+00:00")
    await hass.config.async_set_time_zone("Europe/Berlin")
    entry = MockConfigEntry(
        domain=DOMAIN,
        version=2,
        entry_id="GOLDEN",
        data={
            "accounts": [{"username": "u@example.com", "password": "x"}],
            "members": [
                {"canonical": c, "display_name": d}
                for c, d in [("alice", "Alice Test"), ("bob", "Bob Test"), ("anna", "Anna Test")]
            ],
        },
    )
    entry.add_to_hass(hass)
    bus = []
    for name in (
        "spond_event_added",
        "spond_event_changed",
        "spond_event_removed",
        "spond_event_cancelled",
        "spond_task_assigned",
    ):
        hass.bus.async_listen(name, lambda e: bus.append({"type": e.event_type, **e.data}))
    with patch(PATCH, side_effect=lambda *a, **k: client(EVENTS_1)):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    states = {
        s.entity_id: {"state": s.state, "attributes": dict(s.attributes)}
        for s in hass.states.async_all()
        if "spond" in s.entity_id
    }
    freezer.move_to("2026-12-11T08:30:00+00:00")
    with patch(PATCH, side_effect=lambda *a, **k: client(EVENTS_2)):
        await entry.runtime_data.async_refresh()
        await hass.async_block_till_done()
    actual = {
        "states": states,
        "bus_after_second_poll": sorted(
            bus, key=lambda b: (b["type"], b.get("uid", ""), b.get("member", ""))
        ),
    }
    actual = json.loads(json.dumps(actual, cls=JSONEncoder))
    expected = json.loads(
        (Path(__file__).parent / "fixtures" / "golden_export_v0.17.0.json").read_text(
            encoding="utf-8"
        )
    )
    # HA-owned presentation attributes may vary between supported HA versions.
    # Require exact integration-owned export attributes and event bus payloads.
    assert actual["states"].keys() == expected["states"].keys()
    for entity_id, state in expected["states"].items():
        if entity_id.endswith(("_events_today", "_tasks")):
            assert actual["states"][entity_id]["state"] == state["state"]
            expected_attrs = {
                k: v
                for k, v in state["attributes"].items()
                if k not in {"friendly_name", "state_class", "unit_of_measurement"}
            }
            actual_attrs = {
                k: v
                for k, v in actual["states"][entity_id]["attributes"].items()
                if k not in {"friendly_name", "state_class", "unit_of_measurement", "icon"}
            }
            assert actual_attrs == expected_attrs, entity_id
    assert actual["bus_after_second_poll"] == expected["bus_after_second_poll"]
