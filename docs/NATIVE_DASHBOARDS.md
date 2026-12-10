# Native Lovelace dashboard examples

Optional, read-only examples for Home Assistant. No custom card, additional
resource, Spond login or polling is required. Add each YAML snippet using the
manual card editor. Replace the fictional entity IDs with your own IDs from
Settings > Devices & services > Spond Tracker. Examples use English labels;
adapt them to your dashboard language.

## Compact next event (mobile)

```yaml
type: markdown
title: Next Spond event
content: >-
  {% set entity = 'sensor.spond_alice_events_today' %}
  {% set event = state_attr(entity, 'next_event') %}
  {% set labels = {'accepted': 'Accepted', 'unanswered': 'Awaiting reply',
    'not_invited': 'Not invited yet', 'waitinglist': 'Waiting list',
    'declined': 'Declined', 'cancelled': 'Cancelled'} %}
  {% if not has_value(entity) %}
    Spond data unavailable.
  {% elif not event %}
    No upcoming event.
  {% else %}
    {% set start = as_datetime(event.get('start'), none) %}
    {% set meetup = as_datetime(event.get('meetup'), none) %}
    **{{ event.get('title', 'Event') | e }}**

    {{ as_local(start).strftime('%d.%m.%Y · %H:%M') if start else 'Time unknown' }}

    {% if meetup %}Meet-up: {{ as_local(meetup).strftime('%d.%m. · %H:%M') }}{% endif %}

    Status: {{ labels.get(event.get('status'), 'Unknown') }}

    {% if event.get('location') %}Location: {{ event.location | e }}{% endif %}

    {% set location = event.get('location_raw') or {} %}
    {% set lat = location.get('latitude') | float(none) %}
    {% set lon = location.get('longitude') | float(none) %}
    {% if lat is not none and lon is not none and -90 <= lat <= 90 and -180 <= lon <= 180 %}
      [Open map](https://www.google.com/maps/search/?api=1&query={{ lat }},{{ lon }})
    {% endif %}
  {% endif %}
```

The optional map link opens an external service only when selected. The
card uses Home Assistant's local time zone. The RSVP status is shown as
text, not merely as a color or icon.

## Upcoming events

```yaml
type: markdown
title: Upcoming Spond events
content: >-
  {% set entity = 'sensor.spond_alice_events_today' %}
  {% set events = state_attr(entity, 'upcoming_events') or [] %}
  {% set labels = {'accepted': 'Accepted', 'unanswered': 'Awaiting reply',
    'not_invited': 'Not invited yet', 'waitinglist': 'Waiting list'} %}
  {% if not has_value(entity) %}
    Spond data unavailable.
  {% elif not events %}
    No upcoming events.
  {% else %}
    {% for event in events[:5] %}
      {% set start = as_datetime(event.get('start'), none) %}
      **{{ as_local(start).strftime('%d.%m. · %H:%M') if start else 'Time unknown' }} — {{ event.get('title', 'Event') | e }}**

      {{ labels.get(event.get('status'), 'Unknown') }}

    {% endfor %}
    Showing {{ [events | length, 5] | min }} of {{ state_attr(entity, 'upcoming_count') }} visible events.
  {% endif %}
```

The integration exposes at most ten events in this attribute; the example
shows five. Declined and cancelled events are excluded by the sensor.
Do not use this truncated list to reconcile or delete external calendar events.

## Tasks

```yaml
type: markdown
title: Spond tasks
content: >-
  {% set entity = 'sensor.spond_alice_tasks' %}
  {% set tasks = state_attr(entity, 'tasks') or [] %}
  {% if not has_value(entity) %}
    Spond data unavailable.
  {% elif not tasks %}
    No tasks.
  {% else %}
    {% for task in tasks %}
      **{{ task.get('task', 'Task') | e }}** — {{ task.get('event', '') | e }}

      {% if task.get('snoozed_until') %}Snoozed{% elif task.get('status') == 'accepted' %}Accepted{% elif task.get('status') == 'unanswered' %}Awaiting reply{% else %}Unknown{% endif %}

    {% endfor %}
  {% endif %}
```

## Connection and refresh

Use an Entities card with your entry-wide connection status, last successful
poll and refresh button. The IDs below are placeholders; select the actual
entities from the diagnostic device. Refresh is an explicit user action.

```yaml
type: entities
title: Spond status
show_header_toggle: false
entities:
  - entity: sensor.spond_connection_status
    name: Connection
  - entity: sensor.spond_last_success
    name: Last successful refresh
  - entity: button.spond_refresh
    name: Refresh
```

## Native calendar

```yaml
type: calendar
entities:
  - calendar.spond_alice
```

## Mobile layout

Place the next-event card at the top, then the upcoming list. Keep tasks
and diagnostics on a secondary view if space is limited. The existing
calendar can remain on a separate view. All examples can be used independently.

## Manual acceptance checks

- Replace entity IDs and verify accepted, unanswered, not-invited and
  waiting-list states with fictional or local data.
- Verify missing event, missing meetup, missing coordinates and unavailable
  entity do not render misleading dates or map links.
- Check local time across a UTC day boundary and daylight-saving transition.
- Compare displayed counts with sensor attributes; verify no extra polling
  and no changes to existing exports or entity IDs.
- Check narrow mobile layout and desktop, light and dark themes; verify the
  map link and explicit refresh action.
- Verify snoozed tasks are distinguishable from unanswered tasks.

These snippets are documentation examples, not a separately installed
frontend component. Runtime rendering in Home Assistant must be verified
on an actual installation.
