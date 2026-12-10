# Spond Tracker — development context

This is the HACS custom integration fork maintained at
https://github.com/fischmal/ha-spond-tracker, based on the original MIT-licensed
agjendem/ha-spond-tracker. Fork issues belong in the fork. Do not send upstream
changes without explicit approval.

## Workflow

Use Python 3.14 and install requirements-dev.txt. Work on a branch and open a PR
against main. Do not merge, tag or publish without maintainer approval.
The release-please workflow is manual-dispatch only; the fork uses manual
releases. Keep manifest.json and .release-please-manifest.json aligned with the
intended version. See CONTRIBUTING.md.

```bash
ruff check .
ruff format --check .
pytest --cov=custom_components.spond_tracker --cov-report=term-missing --cov-fail-under=95
mypy
```

CI also checks translations, Hassfest, HACS and runtime dependency audit.
PR #10 verified 441 tests, 1150/1169 statements (98.37%) and all seven checks.
All ten runtime modules individually exceed 95% statement coverage.
Strict mypy covers helpers, localization, the HTTP client and error classifier. Neither coverage
nor the voluntary quality inventory establishes official HA certification.

## Architecture and invariants

- Coordinator owns complete snapshots, polling, diff events and task actions.
  Runtime data lives on entry.runtime_data; auth retry counters are per-entry
  in memory and survive setup retries.
- spond_helpers.py normalizes API records into typed dictionaries.
- sensor.py and calendar.py expose stable entity IDs and event UIDs.
- config_flow.py handles setup, account management and reauthentication.
- api_errors.py classifies explicit HTTP errors; never log raw exception bodies.
- diagnostics.py exposes aggregates only, not account or member data.
- Invalid, incomplete, capped or contradictory same-member polls are rejected.
  The last complete snapshot remains internal; HA removes export attributes
  when an entity is unavailable.
- Distinct own member IDs with a shared first-name key and inconsistent RSVP
  values become unknown for that event. Ambiguous personal task assignments
  are suppressed; a localized per-entry repair issue explains the limitation.
- Three consecutive classified auth failures for an account trigger reauth.
  Token-less login responses are not proof of invalid credentials; do not describe
  this as definitive credential validation.
- API operations have a 60-second timeout per account/discovery/task response.
- Preserve the live export keys, last_updated meaning (successful poll time),
  stable IDs and technical statuses. Never infer cancellation from missing
  data or spond_event_removed.
- Detailed live event/task attributes are excluded from Recorder history.
  Numeric states remain recorded. Live attributes may contain personal data.

## Translations and privacy

Keep strings.json and translations/en.json synchronized and maintain key and
placeholder parity in English, German and Norwegian (nb). Runtime calendar
strings belong in calendar_translations/. Keep examples synthetic and do not
commit credentials, private host addresses, real family data or diagnostics.

## Quality and roadmap

Use docs/QUALITY_REVIEW.md for measured evidence and known gaps,
docs/REVIEW_AND_UX_ROADMAP.md for future work, and
docs/RELEASE_READINESS_0.15.0.md for the release gate.
No official quality tier is claimed. Preserve compatibility and prefer native
HA functionality. The optional Lovelace card is a separate frontend project.
