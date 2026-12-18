# Spond Tracker for Home Assistant

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz/docs/faq/custom_repositories)
[![Latest release](https://img.shields.io/github/v/release/fischmal/ha-spond-tracker?display_name=tag&sort=semver)](https://github.com/fischmal/ha-spond-tracker/releases)
[![Validate](https://github.com/fischmal/ha-spond-tracker/actions/workflows/validate.yml/badge.svg?branch=main)](https://github.com/fischmal/ha-spond-tracker/actions/workflows/validate.yml)
[![Lint](https://github.com/fischmal/ha-spond-tracker/actions/workflows/lint.yml/badge.svg?branch=main)](https://github.com/fischmal/ha-spond-tracker/actions/workflows/lint.yml)
[![License: GPL-3.0](https://img.shields.io/badge/License-GPL--3.0-blue.svg)](./LICENSE)

> This is a fork of [agjendem/ha-spond-tracker](https://github.com/agjendem/ha-spond-tracker) with calendar export extensions. See the [quality review and roadmap](docs/QUALITY_REVIEW.md) for the voluntary quality assessment; no official Home Assistant quality tier is claimed.
>
> **Unofficial integration** — not affiliated with or endorsed by [Spond](https://spond.com).

A native Home Assistant integration that syncs [Spond](https://spond.com)
events and tasks — one calendar per tracked member, per-member sensors, and
poll-based change notifications on the HA event bus.

Built for households where one or more Spond accounts cover overlapping group
members. Events are deduplicated across accounts and matched to the right
member by first name.

## Features

- **Per-member calendars** — one calendar entity per tracked member showing
  upcoming Spond events with status, location, and task details.
- **Task events** — tasks assigned to a member appear as separate calendar
  entries (`📋` prefix) at the event's start time.
- **Multi-account** — add multiple Spond accounts; events are deduplicated
  across them automatically.
- **Status-aware** — accepted / declined / unanswered / waitinglist /
  cancelled shown as emoji prefixes. Declined events are hidden from the
  calendar. Cancelled events stay visible with a `🚫` prefix.
- **Unsent invitations** — optionally include events whose invitation has not
  gone out yet, marked `🕗 (Title)` so they read as provisional rather than as
  something you have failed to answer. Off by default; see
  [Showing unsent invitations](#showing-unsent-invitations).
- **Per-member sensors** — event count for today and task count, with full
  detail in attributes.
- **HA event bus** — fires `spond_event_added`, `spond_event_removed`,
  `spond_event_changed`, `spond_event_cancelled`, and `spond_task_assigned`
  between polls. Use these to drive notifications and automations.
- **Localization** — Home Assistant UI and calendar text in English (default),
  German (`de`) and Norwegian Bokmål (`nb`). Follows your HA language setting
  automatically. Technical status values and export keys are not translated.

## Installation

### Via HACS (recommended)

1. HACS → menu (top right) → **Custom repositories**
2. URL: `https://github.com/fischmal/ha-spond-tracker`, Category: **Integration**
3. **ADD**, then find *Spond Tracker* in the Integration list → **Download**
4. Restart Home Assistant.
5. Go to **Settings → Devices & Services → Add Integration → Spond Tracker**
   and follow the setup wizard.

### Manual

Copy `custom_components/spond_tracker/` into your HA config directory under
`custom_components/`. Restart Home Assistant, then add the integration via UI.

## Prerequisites

- Home Assistant 2026.3 or newer (runs on Python 3.14)
- One or more [Spond](https://spond.com) accounts

## Configuration

Setup is fully UI-based. The wizard walks through:

1. **Credentials** — Spond username (email or phone number) and password.
2. **Members** — multi-select which family members to track. Members are
   discovered from your Spond events automatically; one entry per first name.

Under **Settings → Devices & services → Spond Tracker → Configure**, choose
**Polling and event window**, **Manage tracked members**, **Add Spond account**
or **Remove Spond account**. Removal appears only for multiple accounts.
Changing accounts or members preserves saved polling options.

This cloud integration supports Spond accounts and the members you select.
It requires no physical hardware. Automations use standard Home Assistant
event triggers (see the event list below). There are no separate Spond
trigger or condition platforms.

Available settings and actions include the following.

- Change the poll interval (default 30 minutes, range 5–1440).
- **Night polling interval** — 0–1440 minutes. 0 (the default) polls at the same rate around
  the clock. See [Polling less overnight](#polling-less-overnight).
- **Night starts / Night ends** — the quiet window in HA local time, 23:00 to 06:00 by default.
- **Manage tracked members** — re-checks every configured account and lets you
  tick members on or off. Use this when someone was missing at setup time:
  members are only discovered from upcoming events, so anyone whose season had
  not started yet was never offered. Members already tracked stay on the list
  even when they currently have no events, and unticking one removes its
  calendar, sensors, and device.
- **Show events whose invitation has not been sent yet** — off by default; see
  below.
- **Days ahead to fetch events** — 1–180 days, default 60.
- **Days ahead to look for unsent invitations** — 1–60 days, default 14, never more than
  the window above.
- Add a second (or third) Spond account.
- Remove an account without deleting tracked members. Remove unwanted members
  explicitly via Manage tracked members. Accounts already configured in another
  entry cannot be added again (case-insensitive comparison).

### Polling less overnight

Nothing observable happens in the small hours. Measured across 168 upcoming
events on two accounts: 96% of invitations are sent between 09:00 and 21:00,
none between 01:00 and 08:00, and no event starts between 22:00 and 08:00.

Setting a night interval therefore costs nothing in freshness. It is off by
default; set it to something longer than the daytime interval to use it. A
value shorter than or equal to the daytime interval is ignored rather than
obeyed, since polling harder at night is never what anyone means.

The last poll of the night is shortened so it lands exactly when the window
closes, instead of overshooting into the morning. With a 30-minute day interval
and a 3-hour night interval from 23:00 to 06:00, the polls run 23:00, 02:00,
05:00, 06:00, and then every 30 minutes — so anything reading Spond data over
breakfast sees a fresh picture rather than one from the middle of the night.

Quiet hours are evaluated in the Home Assistant instance's local time, and a
window that wraps past midnight is handled as one continuous stretch.

### Showing unsent invitations

Clubs usually create a whole season at once and let Spond send each invitation
a few days before the event. Until that moment Spond hides the event from the
API unless it is explicitly asked for, so by default a calendar only reaches a
few days into the future — the rest of the season exists but is invisible.

Turning this option on asks for those events too. Expect a much larger
response: a typical account returns roughly 20 events over 60 days without
them and roughly 170 with them, which is why the option is off by default.

Spond embeds the full recipient list — every player plus their guardians — in
each event, so how far ahead you look is the main thing that decides how much
gets downloaded. Measured across two accounts, as gzipped bytes on the wire:

| Window | Events | Downloaded |
|---|---|---|
| 7 days | 49 | 202 KB |
| 14 days | 94 | 433 KB |
| 30 days | 208 | 1.0 MB |
| 60 days | 315 | 1.7 MB |

So the two horizons are separate settings. Confirmed events are few and cheap
and worth having far ahead — a tournament two months out belongs in the
calendar. Uninvited ones are the bulk of the payload and the least useful far
out: nothing can be answered yet and the plans still change. With the option on
the integration therefore makes two requests per account, one for confirmed
events over the full window and one for everything over the shorter horizon:

| Strategy | Downloaded | Confirmed events reach |
|---|---|---|
| Everything over 60 days | 1.7 MB | 60 days |
| Everything over 14 days | 433 KB | 14 days |
| **60-day window, 14-day horizon** (default) | **719 KB** | **60 days** |

Shortening only the horizon costs no tasks in practice — assignments land days,
not months, before the event. At a 30-minute interval the default works out
around 34 MB a day, or 26 MB with night polling enabled.

Spond sends no `ETag` or `Last-Modified` and answers `Cache-Control: no-cache`,
so conditional requests are not an option — every poll transfers the full
response.

Once an event is included, it needs distinguishing. Spond keeps everyone in
`unansweredIds` until the invitation goes out, so a not-yet-announced event is
reported exactly like one you have been ignoring. This integration gives it a
status of its own, `not_invited`:

- Calendar summary reads `🕗 (Training)` rather than `❓ Training`.
- The description says when the invitation is due to go out.
- Event attributes carry `invited: false` and `invite_time`, and the events
  sensor exposes `not_invited_count`.
- The moment the invitation is sent, the event switches to `unanswered` on the
  next poll and fires `spond_event_changed` with `invited` among the changed
  fields — a clean trigger for "you can answer this now" notifications.

## What gets created

### Calendars

One `calendar.<member>` entity per tracked member. Each entry shows:
- **Summary**: `{emoji} {event title}` — emoji reflects the RSVP status
- **Description**: status, meet-up and start time (when Spond has a separate
  meet-up time, e.g. `Meet-up: 18:40` / `Match start: 19:40`), location,
  address, your tasks, full task list
- **Task entries**: `📋 {task name} — {event title}` at the event's start time

### Sensors

| Sensor | State | Attributes |
|--------|-------|------------|
| `sensor.spond_<member>` | Events today (int) | `today_events`, `next_event`, `upcoming_events` |
| `sensor.spond_<member>_tasks` | Active tasks (int) | `tasks` list with event, time, co-assignees, `status`, `task_type`, `adults_only` |

Each event in `today_events`, `next_event` and `upcoming_events` carries `meetup` (ISO 8601 UTC, or `null` when
the event has no separate meet-up time) and `match` (`true` for match events).

For external calendar automations, the events sensor also exposes:

- `all_events`: all events fetched for the member, including declined and cancelled events.
- `all_events_count`: the number of entries in `all_events`.
- `location_raw` on each event: available location metadata, including original
  `latitude` and `longitude`, address and postal code. It is an empty dictionary
  when no location is supplied.

The existing `upcoming_events` list remains limited to ten visible events.
The full list is still bounded by the configured fetching windows and API
results; absence from the list does not establish that an event was cancelled.
Address and coordinate changes are included in event change detection.
Invalid or incomplete coordinate pairs are omitted; the event and available
address metadata are kept.

A successful poll requires a complete response from every configured account
and every requested window. Malformed or truncated responses and request
failures leave the last successful coordinator snapshot intact, mark entities
unavailable, and do not emit removal events from partial data. Export
automations must check entity availability, the presence of `all_events`, and
the `last_updated` timestamp. HA removes these attributes when the sensor is
unavailable; abort the export rather than replacing missing data with an
empty list. A valid empty list from a successful poll is different.
Requests are bounded to 60 seconds per account, discovery or task response.
Reauthentication is requested after three consecutive classified auth
failures for any account; a successful or non-auth failure resets that
account's counter. The native HTTP client distinguishes explicit HTTP 401/403 from rate limits,
server errors and token-less or malformed login responses. Tokens are cached
in memory per account; reads retry once on HTTP 401, task writes are never
automatically replayed. Each configuration entry reuses a cookie-free session
with HA-managed transport. Sessions and tokens are cleared on unload. The integration no longer requires the external Spond SDK.
A manual Home Assistant `homeassistant.update_entity` action requests a refresh
through the coordinator and may be debounced; exporting to an external system
does not itself refresh Spond. A later successful poll restores availability.
Conflicting response statuses for the same member ID and event (across accounts
or overlapping fetch windows) also reject the entire poll. No arbitrary RSVP
is published and no cancellation is inferred. Distinct member IDs sharing a
first-name key are handled as described in Known limitations. Repeated conflicts require
checking the account configuration or Spond data. Calendar entries with
missing, malformed, timezone-less or non-increasing start/end timestamps
are omitted from the HA calendar view; the live export data remains available.
See [Recorder / history](#recorder--history) for storage considerations and
[release readiness](docs/RELEASE_READINESS_0.15.0.md) for a safe external export
example and validation checklist.

Tasks on an event whose invitation is still unsent carry `invited: false` and
`invite_time`, and their calendar entry is parenthesised the same way.

A task's `status` is `accepted`, `unanswered`, or `declined` — Spond asks named people and waits for an answer. Declined tasks are excluded from the count and the attribute list; an unanswered one is still counted, because that is exactly the task that needs chasing.

### Event bus

| Event | Fired when | Key fields |
|-------|-----------|------------|
| `spond_event_added` | New event appears between polls | `member`, `title`, `start`, `status`, `uid` |
| `spond_event_removed` | Event disappears from the fetched/filtered snapshot; not a cancellation | `member`, `title`, `start`, `uid`, `reason` |
| `spond_event_changed` | Field changed (title, time, location, status) | `member`, `title`, `start`, `changed_fields`, `uid` |
| `spond_event_cancelled` | Event flipped to cancelled | `member`, `title`, `start`, `location`, `uid` |
| `spond_task_assigned` | New task assigned to member | `member`, `title`, `start`, `task`, `status`, `uid` |

`member` is the lowercased first name (e.g. `alice`).

`reason: snapshot_missing` means only that an event is no longer present in a
successful bounded snapshot. It does not prove deletion or cancellation.
Never delete an external calendar entry solely on this signal. The first
successful poll after setup/reload establishes a new comparison baseline;
changes during downtime are not replayed. Task responses are rejected while
the snapshot is unavailable or if the selected task changes while waiting
for the API lock. Refresh and select the task again in that case.

### Example automation

```yaml
alias: "Spond: new task assigned"
trigger:
  - platform: event
    event_type: spond_task_assigned
    event_data:
      member: alice
action:
  - service: notify.mobile_app_alice_phone
    data:
      title: "New Spond task"
      message: "{{ trigger.event.data.task }} ({{ trigger.event.data.title }})"
```

## Actions

| Action | What it does |
|--------|--------------|
| `spond_tracker.respond_to_task` | Accepts or declines a task in Spond on behalf of the targeted member. |
| `spond_tracker.snooze_task` | Hides a task from the sensor count for a while, without answering it. |

Both take a `task` uid, which every entry in the tasks sensor's `tasks`
attribute carries as `uid`. Target any entity belonging to the member — the
tasks sensor is the natural choice.

```yaml
action: spond_tracker.respond_to_task
target:
  entity_id: sensor.spond_alice_tasks
data:
  task: "1A2B3C::Drive the ice resurfacer"
  response: accept        # or: decline
```

Snoozing is a Home Assistant idea, not a Spond one: Spond knows only accepted,
declined and unanswered, so "ask me later" is remembered on this side. A
snoozed task drops out of the sensor's state but stays in the `tasks`
attribute with a `snoozed_until` timestamp, and reappears when the snooze runs
out. Answering a task clears the snooze for that member. Snoozes are stored
per configuration entry and member; existing legacy snoozes are copied and
migrated against the first complete task snapshot.

```yaml
action: spond_tracker.snooze_task
target:
  entity_id: sensor.spond_alice_tasks
data:
  task: "1A2B3C::Drive the ice resurfacer"
  duration: "04:00:00"    # or: until: "2026-08-30 18:00:00"
```

Give neither `duration` nor `until` and the task stays quiet for 24 hours. A
`duration` of `0` clears an existing snooze.

Pair them with an actionable notification to answer a duty from your phone:

```yaml
alias: "Spond: ask about unanswered tasks"
triggers:
  - trigger: event
    event_type: spond_task_assigned
    event_data:
      member: alice
      status: unanswered
actions:
  - action: notify.mobile_app_alice_phone
    data:
      message: "{{ trigger.event.data.task }} — {{ trigger.event.data.title }}"
      data:
        actions:
          - action: SPOND_ACCEPT
            title: Accept
          - action: SPOND_SNOOZE
            title: Later
```

## Automation blueprints

The repo ships four blueprints that turn event-bus events into mobile
notifications without writing automation YAML. Import via the badges below:

[![Import: new task](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Ffischmal%2Fha-spond-tracker%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fspond_new_task.yaml) **new task**

[![Import: event cancelled](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Ffischmal%2Fha-spond-tracker%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fspond_event_cancelled.yaml) **event cancelled**

[![Import: event changed](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Ffischmal%2Fha-spond-tracker%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fspond_event_changed.yaml) **event changed**

[![Import: task reminder](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Ffischmal%2Fha-spond-tracker%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fspond_task_reminder.yaml) **task reminder (before a task starts)**

## Use cases

### Push notifications for tasks and events

The most common use case is sending a mobile push notification whenever
something changes in Spond — a new training is scheduled, a match is
cancelled, a time slot is updated, or a task is assigned. The integration
fires HA bus events between polls for all of these:

| Event | When |
|-------|------|
| `spond_event_added` | New training/match/event discovered |
| `spond_event_changed` | Title, time, location, or status changed |
| `spond_event_cancelled` | Event flipped to cancelled |
| `spond_event_removed` | Event disappeared from the snapshot; not a cancellation |
| `spond_task_assigned` | A duty/task assigned to the member |

The four importable blueprints in this repo cover the most common
scenarios out of the box (see [Automation blueprints](#automation-blueprints)).
For custom logic you can target any event directly:

```yaml
alias: "Spond: notify cancelled event (Alice)"
trigger:
  - platform: event
    event_type: spond_event_cancelled
    event_data:
      member: alice
action:
  - service: notify.mobile_app_alice_phone
    data:
      title: "Event cancelled ❌"
      message: >
        {{ trigger.event.data.title }}
        ({{ trigger.event.data.start | as_timestamp | timestamp_custom('%a %b %-d %H:%M') }})
```

```yaml
alias: "Spond: notify new event (Alice)"
trigger:
  - platform: event
    event_type: spond_event_added
    event_data:
      member: alice
action:
  - service: notify.mobile_app_alice_phone
    data:
      title: "New Spond event 📅"
      message: >
        {{ trigger.event.data.title }}
        {{ trigger.event.data.start | as_timestamp | timestamp_custom('%a %b %-d %H:%M') }}
        {% if trigger.event.data.location %} — {{ trigger.event.data.location }}{% endif %}
```

```yaml
alias: "Spond: notify new task (Alice)"
trigger:
  - platform: event
    event_type: spond_task_assigned
    event_data:
      member: alice
action:
  - service: notify.mobile_app_alice_phone
    data:
      title: "New Spond task 📋"
      message: >
        {{ trigger.event.data.task }}
        for {{ trigger.event.data.title }}
        ({{ trigger.event.data.start | as_timestamp | timestamp_custom('%a %b %-d %H:%M') }})
```

Repeat each automation per family member with their own notification target.

### Daily activity overview

Each tracked member has a `sensor.spond_<member>` with today's event count
and a full `calendar.spond_<member>` entity. Combine these in a morning
briefing — either as a dashboard card or as a spoken/text notification sent
at a fixed time each day.

**Template sensor — today's events as a text summary:**

```yaml
template:
  - sensor:
      - name: "Alice Spond today"
        state: "{{ state_attr('sensor.spond_alice', 'today_count') }} event(s)"
        attributes:
          summary: >
            {% set evs = state_attr('sensor.spond_alice', 'today_events') %}
            {% if evs %}
              {% for e in evs %}
                {{ e.title }} at {{ e.start | as_timestamp | timestamp_custom('%H:%M') }}
                ({{ e.status }}){{ '\n' if not loop.last }}
              {% endfor %}
            {% else %}
              No events today.
            {% endif %}
```

**Morning notification — sent at 07:00:**

```yaml
alias: "Spond: morning summary"
trigger:
  - platform: time
    at: "07:00:00"
action:
  - service: notify.mobile_app_family_group
    data:
      title: "Spond today"
      message: >
        {% for member in ['alice', 'bob'] %}
          {% set s = 'sensor.spond_' ~ member %}
          {% set n = state_attr(s, 'today_count') | int(0) %}
          {% if n > 0 %}
            {{ member | title }}: {{ n }} event(s)
            {% for e in state_attr(s, 'today_events') %}
              • {{ e.title }} {{ e.start | as_timestamp | timestamp_custom('%H:%M') }}
            {% endfor %}
          {% endif %}
        {% endfor %}
```

For compact next-event, upcoming events, tasks, diagnostics and mobile layouts,
see the [native Lovelace dashboard examples](docs/NATIVE_DASHBOARDS.md).
No custom frontend card is required.

**Dashboard card** — use the `calendar` card and add `calendar.spond_alice`,
`calendar.spond_bob`, etc. as sources. You get a shared family activity view
directly on your Home Assistant dashboard, including tasks as separate entries.

## Data updates

The integration polls Spond once every **30 minutes** by default. You can
change the interval in **Options** (Settings → Devices & Services →
Spond Tracker → Configure → Polling and event window) to any value between 5 and 1440 minutes.

Each poll requests events whose end time falls within the configured horizon
(default 60 days, maximum 180 days). Unsent invitations use their own optional,
shorter window. Each request has a 400-event ceiling; reaching it rejects the
snapshot. A successful poll refreshes entities. Any failed account/window,
malformed response or contradictory duplicate event status rejects the entire
snapshot: the coordinator retains its last successful data, and entities are
marked unavailable. A later successful complete poll restores availability.

Change detection runs after every poll and fires HA bus events for any
additions, removals, or changes since the previous poll.

## Known limitations

- **Same first name across your own tracked members** — the first token of
  the Spond first name (lowercased) is the key that groups one person across
  groups and accounts, so two *tracked* people sharing a first name would
  collapse into one. If distinct own member IDs for the same event collide,
  differing RSVP values become `unknown`, ambiguous personal task assignments
  are suppressed, and a per-entry repair issue explains the limitation.
  Other events remain available. Contradictory responses for the same member
  ID still reject the complete poll. Strangers are matched by member ID.
- **Account removal** — tracked members and their entities are retained.
  Remove unwanted members explicitly via Manage tracked members.
- **Same-name tasks** — when a fetched event contains distinct task IDs with
  the same name, each actionable task uses an ID-qualified key. Use the current
  tasks sensor key for actions; old name-only keys are not resolved arbitrarily.
  Keys and task-calendar UIDs may change as names become ambiguous or unique.
  Event UIDs and event export fields are unchanged.
- **Members are discovered from events** — someone with no upcoming events is
  invisible to Spond's API, so they cannot be offered at setup. Re-run
  **Options → Manage tracked members** once their season starts.
- **Fetch window** — events are requested by end time within the window
  (60 days by default, configurable). Events beyond it will not appear in the
  calendar.
- **Unsent invitations are opt-in** — with the option off, events only become
  visible once their invitation is sent, which for many clubs is a few days
  before they happen.
- **Poll-based change detection** — event bus events (`spond_event_added`,
  etc.) are fired between polls, not in real time. Expect up to one
  poll-interval of delay.
- **Spond API** — this integration uses a native asynchronous HTTP client for the unofficial Spond API, informed by the earlier [Olen/Spond](https://github.com/Olen/Spond) client.
  Backend changes may require an integration update.

## Recorder / history

The event sensor keeps `today_events`, `upcoming_events`, `all_events`,
`next_event` and `last_updated` available in its live state, but excludes them
from Recorder history to avoid large database entries. The tasks sensor also
excludes its detailed `tasks` attribute from history. Numeric states and
count attributes remain recordable. No configuration change is needed.

If you do not need any history for Spond sensors (including the task sensor),
you may additionally exclude the entities in `configuration.yaml`:

```yaml
recorder:
  exclude:
    entity_globs:
      - sensor.spond_*
```

## Diagnostics

Downloaded diagnostics contain aggregate counts, polling settings, language,
and last successful poll information, not usernames, passwords, member names,
event details, or task details. Review diagnostics before sharing.

## Troubleshooting

- **No events appearing** — check HA logs (Settings → System → Logs) for
  errors under the `spond_tracker` domain. Poll details are available at debug level.
- **Entities unavailable** — the coordinator marks all entities unavailable
  when a complete consistent snapshot cannot be obtained. Check credentials,
  connectivity, event windows and possible conflicting responses. The
  integration logs availability transitions; after repeated failures it creates
  a repair issue, which is cleared on recovery.
- **Poll not running** — the poll interval is configurable in Options
  (Settings → Devices & Services → Spond Tracker → Configure).
- **Member name collision** — see [Known limitations](#known-limitations).

## Removing the integration

1. **Settings → Devices & Services → Spond Tracker**
2. Click the three-dot menu → **Delete**
3. Confirm. HA unloads the integration's entities. Remove the HACS download
   separately if desired and restart Home Assistant. Review automations,
   dashboards and external exports referencing the old entities. Removing the
   integration does not cancel events in Spond or delete copies already written
   to external calendars.

## Development

Requires **Python 3.14** (the pinned HA test suite targets HA 2026.x).

```bash
git clone https://github.com/fischmal/ha-spond-tracker.git
cd ha-spond-tracker
python3.14 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

Run the same checks CI runs:

```bash
ruff check .
ruff format --check .
pytest --cov=custom_components.spond_tracker --cov-report=term-missing
mypy
```

CI enforces at least 95% overall statement coverage and strict mypy across
all integration modules. The test matrix covers HA 2026.3.1, 2026.9.1 and
2026.10.4, including a synthetic golden-export regression test. CI also
validates HACS/Hassfest and translations. The runtime dependency audit skips installation when the manifest has no additional requirements; it does not audit the entire HA environment.

See [CONTRIBUTING.md](./CONTRIBUTING.md) for commit conventions and the
release workflow.

## License

GPL-3.0 — see [LICENSE](./LICENSE). The fork retains the upstream license
and attribution; the external Olen/Spond runtime dependency was removed in v0.16.0.

## Acknowledgements

This fork builds on the original [agjendem/ha-spond-tracker](https://github.com/agjendem/ha-spond-tracker). Fork-specific issues belong in [this repository](https://github.com/fischmal/ha-spond-tracker/issues), not upstream.

The fork is maintained by [fischmal](https://github.com/fischmal), with AI-assisted development using ChatGPT (OpenAI) and independent reviews using Claude (Anthropic). See [Contributors and acknowledgements](CONTRIBUTORS.md) for roles and upstream credits.

## Entry-wide controls and diagnostics

Each configuration entry has a separate **Spond Tracker** service device. Its **Refresh now** button uses the coordinator's existing refresh debouncer, including during a temporary outage. **Connection status** reports the result of the last poll (`connected`, `error`, `reauth_required`), not a continuous network test. **Last successful poll** retains the timestamp of the last complete snapshot while the entry remains loaded, even if later polls fail. It is not persisted across restarts. Optional fetched event/task counts are disabled by default; when enabled, they count member records, not globally unique events, and become unavailable on a failed poll. Existing member entities and export attributes are unchanged. The refresh button cannot bypass HA reauthentication or recover an unloaded entry.

Credential forms use masked password fields and existing-account selectors for reauthentication/reconfiguration. Polling options include additional field descriptions. HACS country restriction has been removed; this does not imply acceptance into the default HACS catalog.
