# v0.15.0 release readiness

## Verified baseline

PR #10 (merged at 3b69690deaaa2192360fac26e63364c62eb58c68): 441 tests,
98.37% statement coverage (1150/1169), all seven CI checks successful.
All ten runtime modules exceed 95%. This is CI evidence, not live API or
production validation. PR #11 adds documentation and a synthetic HA state
transition regression test; its results must be checked separately.

The independent review was performed against the previous main commit
48e1bd5a0e59ec35abbbc9e4b36dd7ce7ab881f7. R-01, R-03/R-04 and R-08
were addressed in PR #10; longer outages can still cause ambiguous SDK
authentication classifications. R-05 is documented, not fixed.
Other findings remain on the 0.16.0 roadmap.

## Pre-publication checklist

- [ ] All seven checks on PR #11 pass; record exact final main commit.
- [ ] Manifest version and .release-please-manifest.json both equal 0.15.0.
- [ ] Confirm intended HACS minimum remains HA 2026.3.0.
- [ ] Review the existing external export automation and Apps Script guard
      before publishing; no writes/deletes on missing or stale data.
- [ ] Test unavailable and recovered states using synthetic data or an isolated
      test automation/sheet/calendar; never manufacture a production cancellation.
- [ ] Back up HA configuration (including entry and entity registry data).
- [ ] Test the candidate on HA 2026.12.0, using a test installation or manually
      installing the exact candidate before publishing if feasible. The pinned
      CI fixture uses HA 2026.9.1, not the minimum or production version.
- [ ] Confirm the release target and tag point to the exact tested commit.
- [ ] Maintainer explicitly approves publication.

## Export safety contract (R-07)

A complete, successful poll can legitimately produce an empty event list.
An unavailable HA sensor has no export attributes. These states differ.
Check availability, attribute type, count consistency and freshness before
writing a downstream snapshot. Do not convert a missing list into an empty one.
Never advance the source timestamp on a failed poll.

Example HA template condition (replace the example sensor and choose the
freshness budget appropriate to the configured polling/night schedule):

```yaml
condition:
  - condition: template
    value_template: >-
      {% set e = 'sensor.spond_alice_events_today' %}
      {% set events = state_attr(e, 'all_events') %}
      {% set count = state_attr(e, 'all_events_count') %}
      {% set polled = as_timestamp(state_attr(e, 'last_updated'), none) %}
      {{ has_value(e)
         and events is sequence and events is not string and events is not mapping
         and count is integer and count == (events | count)
         and polled is not none
         and 0 <= as_timestamp(now()) - polled <= 8 * 3600 }}
```

This example is not a replacement for the user's existing automation.
The eight-hour budget is illustrative. Also validate the downstream
snapshot independently: source timestamp, expected schema, valid status and
stable UID. Absence from a bounded export, unknown status, malformed data,
or spond_event_removed is never proof of cancellation.

| Scenario | Expected export | Expected external calendar |
| --- | --- | --- |
| Complete fresh list with events | Write one valid snapshot | Apply existing explicit status rules |
| Complete fresh empty list | Write valid empty snapshot | No deletion merely due to absence |
| unavailable or missing attributes | Skip export | Preserve existing entries |
| Stale source timestamp | Skip export | Preserve existing entries |
| Count mismatch or invalid schema | Reject snapshot | Preserve existing entries |
| unknown RSVP after identity collision | Non-destructive status | No automatic cancellation/deletion |
| Recovery | Export new complete snapshot | Resume existing synchronization |

The synthetic HA lifecycle test validates state availability and attributes;
it does not exercise Sheets, Apps Script or guest calendars.

## Installation and post-installation check

- [ ] Confirm installed manifest version 0.15.0 and successful startup.
- [ ] Existing entity IDs and unique IDs unchanged; no reconfiguration required
      for existing supported entries.
- [ ] Confirm sensor availability, all_events_count, list length, last_updated
      and representative RSVP/location fields.
- [ ] Request a manual refresh using homeassistant.update_entity; account for
      coordinator debounce. Verify a later successful source timestamp.
- [ ] Verify native calendar times, meetup, tasks and existing automation targets.
- [ ] Check Recorder for oversized attributes and logs for new errors.
- [ ] Verify diagnostics contain only aggregate data.
- [ ] Verify normal Sheets export and Apps Script reconciliation; confirm
      synthetic failure did not create an empty replacement snapshot.
- [ ] Observe routine operation and recovery over subsequent polling cycles.

If there is a regression, stop external synchronization if necessary, restore
the previous v0.14.0 integration code via HACS/manual installation and restart
HA. Preserve the existing config entry and entity registry. Review any
configuration/storage changes before restoring backups. Do not delete the
integration merely to roll back.

## Draft GitHub/HACS release notes

**v0.15.0 — Reliability, localization and quality**

- German configuration, repair messages and calendar translations.
- Safer handling of conflicting responses, ambiguous member names and invalid
  calendar timestamps.
- Authentication retries across accounts and bounded API request duration.
- Reduced Recorder storage for detailed tasks and improved log privacy.
- Expanded lifecycle, configuration and error-recovery testing, scoped strict
  typing and automated dependency audit.
- Updated documentation and automation blueprints.

Existing entity IDs, Spond event UIDs and export field names are preserved by
design. External exports must skip unavailable entities and stale/missing
attributes; a missing event is not evidence of cancellation.

Independent review completed; remaining improvements are planned for 0.16.0.
No official Home Assistant quality tier is claimed.

Do not publish this draft until release gates are satisfied. Record the
verified final CI figures and actual installation results before tagging.
