# Independent final review — Spond Tracker v0.16.0

Act as an independent senior Python, Home Assistant and security reviewer.
Review the complete repository https://github.com/fischmal/ha-spond-tracker
at the exact merged PR #17 commit (record SHA yourself). Baseline before
PR #17 is 771c2f4bb3227a1c889567570e14eb41aa841f45. Compare with v0.15.0
and PRs #12–#17. Read actual code and tests, not only documentation.
Do not modify code, merge, publish, or access live accounts in this phase.

## Context and invariants

Custom HACS integration, unofficial Spond API, native aiohttp client.
HA minimum advertised 2026.3.0; actual fixture HA 2026.9.1; maintainer
uses HA 2026.12. Baseline CI: 484 passing tests, 97.59% statement coverage,
seven green checks; __init__.py 88.04%, config flow 98.80%. Re-measure after
PR #17. Strict mypy covers four modules, not whole integration.
Latest published release at baseline is v0.15.0; candidate is 0.16.0.

Preserve entity IDs, Spond event UIDs, all_events, all_events_count,
last_updated, location_raw and technical RSVP values. External Sheets and
calendar sync depends on these. Missing/truncated/stale/unavailable data
must never imply cancellation or cause destructive reconciliation.
Use only synthetic names, accounts, coordinates and events.

## Review work packages

1. Native HTTP protocol: compare endpoints and payload shapes against prior
   pinned SDK contract; auth/401 retry, 429/5xx, malformed JSON, timeouts,
   token longevity, session ownership, redirect/security boundaries and
   no replay of task writes. Distinguish assumptions from real API evidence.
2. Snapshot and identity: overlapping fetch windows, multiple accounts,
   duplicate names/tasks, changing duplicate sets, RSVP conflicts,
   cancellation, empty vs partial results, limit handling, recovery,
   timezone/DST, persistent fingerprints and restart behavior.
3. HA lifecycle: setup failure, reload/unload, remove entry, storage,
   repairs, coordinator concurrency/debounce, diagnostics, Recorder,
   config-entry versioning, migration/rollback and stable entity IDs.
4. Privacy/security: credentials, logs, diagnostics, API data validation,
   markdown/map rendering and CI permissions. No real data or secrets.
5. Tests/compatibility: run lint, formatting, pytest with statement and
   branch coverage, mypy and translation parity if feasible. Examine
   behavior and fixture fidelity, missing branches, minimum/current HA
   compatible fixture pins and CI workflow integrity. Do not claim a run
   you did not execute. Compare actual results to baseline.
6. UX: native options menu, localized exceptions, repair guidance, German/
   English/Norwegian parity, mobile Firefox/iPhone layout, accessibility,
   dashboard templates with missing/unknown data, optional frontend
   boundary. Verify examples against actual sensor contracts.
7. Release: version manifests, HACS metadata, changelog, tag/release-please
   behavior, upgrade/rollback, open findings in QUALITY_REVIEW.md,
   REVIEW_AND_UX_ROADMAP.md and RELEASE_READINESS_0.16.0.md. Reassess
   all original R-01–R-21, T1–T5 and H-1–H-4 using prior review if supplied;
   report missing original evidence instead of inventing finding details.
   Reassess 54 HA quality rules against current official guidance;
   custom integration is not certified Core.

## Deliverables

Return one Markdown report with executive summary and release verdict
(GO / CONDITIONAL GO / NO GO), actual commands/results and limitations,
prior-finding disposition matrix, new findings sorted by severity, file
and line evidence, reproducible scenario, confidence, impact, fix,
regression test, migration and compatibility risk. Separate verified
defects, hypotheses and optional enhancements. Include rule-by-rule
quality matrix and a consolidated implementation plan with cohesive PR
blocks; separate release blockers from post-release improvements and
optional frontend. Avoid unnecessary rewrites and unsupported performance
claims. Explicitly identify what still requires live HA/Spond testing.

Save as CLAUDE-REVIEW-ERGEBNIS-v0.16.0.md. Review only; no implementation
until maintainer has assessed the findings.
