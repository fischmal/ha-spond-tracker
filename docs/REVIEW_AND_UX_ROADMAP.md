# Independent review and v0.16.0 roadmap

## Review gate for v0.15.0

After the finalization PR has passed all CI checks and been merged, review the exact main commit before publishing the v0.15.0 release. Use the complete source, tests, manifest, CI workflows, changelog, quality matrix and pinned Spond SDK version. Provide only synthetic test data; do not share real account credentials, member names, calendars, diagnostics containing system details or private HA configuration. The verified PR #8 baseline is 436 tests, 98.49% statement coverage (1111/1128), every measured module above 95%, and seven successful CI jobs. Strict mypy covers helpers and localization; see [review handoff](CLAUDE_REVIEW.md) for the standalone review prompt. No official HA quality tier is claimed.

### Independent review brief (Claude or another independent reviewer)

Review this custom Home Assistant integration as a senior Python/HA maintainer. Do not edit the repository or implement fixes in the first pass. Read the actual source and tests, compare against the official HA contributor guidance and the pinned Spond client, and challenge the architecture rather than trusting prior audit statements.

Prioritize:
1. Snapshot completeness, event identity (including first-name collisions), multiple accounts, overlapping fetch windows, inconsistent RSVP/cancellation records, stale timestamps, changes in API shape, false removals and recovery.
2. HA lifecycle, coordinator concurrency, manual refresh/debounce, authentication and repair issues, config flow, reconfiguration, member removal, session ownership, asynchronous execution, shutdown and delayed storage writes.
3. Privacy and security: credentials, logs, diagnostics, task actions, dependency risks and data retained by Recorder. Review the actual live state and database exclusions.
4. Type boundaries and contracts: typed normalized records vs unvalidated SDK JSON, scoped strict mypy, missing SDK typing, error paths, stable entity IDs, Spond UIDs, export attribute names and status values.
5. Tests: meaningful assertions and recovery, per-module and config-flow coverage, concurrency and real HA fixture fidelity. Do not equate aggregate line coverage with correctness.
6. UX: options discoverability, error messages, localization, accessible status presentation, useful diagnostic entities, refresh action, mobile dashboards. Keep native HA conventions and no mandatory frontend dependency.
7. Reassess the 54-rule evidence inventory without claiming Core certification for a custom integration.

For each finding provide ID, severity (critical/high/medium/low), confidence, file and line, evidence, reproducible scenario, user impact, proposed fix, regression test, compatibility/migration risks, and target release (0.15.0 blocker or 0.16.0 improvement). Distinguish observed defects from hypotheses and optional improvements. Provide a short executive summary, a prioritized backlog and suggested acceptance criteria. Report any areas that could not be verified. No upstream PRs, no automatic changes, no release publication. Preserve public interfaces and do not infer cancellation from missing data.

## v0.16.0 — UX & Observability

Candidate scope, to refine after independent review and screenshots from an actual HA installation:

| ID | Improvement | Acceptance criterion |
| --- | --- | --- |
| UX01 | Native refresh button | Request coordinator refresh, no duplicate parallel requests; accessible localized label/icon; no new API polling interval. |
| UX02 | Last successful poll timestamp and data availability | Optional diagnostic entity or entities with correct HA device class/category and stable IDs; failed attempts never advance the successful timestamp. |
| UX03 | More actionable repair messages | Distinguish connectivity, invalid credentials, fetch-limit and conflicting responses where safe; never expose account or family details. |
| UX04 | Clearer configuration/options | Separate account/member management from polling settings using native HA flows; explain horizons, limits, defaults and zero-member setup; preserve existing options. |
| UX05 | Calendar and mobile dashboard examples | Compact, optional native HA examples for next event, meetup, RSVP and GPS navigation; avoid relying on color/emoji alone. No mandatory custom Lovelace card. |
| UX06 | Localized action failures and accessibility | German/English/Norwegian user-facing errors and consistent descriptions; parity tests. |
| UX07 | HACS discoverability | Review inherited country restriction, description, screenshots and metadata; confirm supported country scope rather than remove restriction blindly. |
| UX08 | Review findings | Prioritize independent review issues by actual impact; document intentional trade-offs and compatibility. |

Existing entities, state units, event UIDs, export keys and technical statuses remain compatible. Optional diagnostic entities must not bloat Recorder or expose personal data. Screenshots/examples must use fictional data. No requirement to redesign the native Home Assistant calendar or the user's existing mobile dashboard. External Google Sheets/Apps Script integration is separate; changes only if required and explicitly reviewed.

## Release sequence

1. Finalization CI green, merge, freeze reviewed commit.
2. Independent review, triage findings. Fix confirmed critical/high release blockers and retest.
3. Publish v0.15.0 with concise HACS release notes; install and verify existing entities, export, Recorder, manual refresh, and downstream calendar behavior.
4. Develop and validate v0.16.0 UX/observability and remaining non-blocking review improvements.

## Post-review implementation sequence (December 2026)

PR #10 combines R-01, R-03/R-04 and R-08 release fixes; R-05 warning and R-07 export contract are documented. PR #11 completes documentation (R-17), release checks and synthetic export-state testing. Actual HA 2026.12 and downstream validation remain pending.

| Block | Findings / scope |
| --- | --- |
| Identity and entry isolation | R-02, R-05, R-06, R-13, R-14; explicit removal, stable IDs and migration |
| API client and lifecycle | R-09, R-15, R-19; owned session, token reuse, real SDK tests |
| Diagnostics and native configuration | UX01–UX04, UX06, UX07; per-entry repairs, status and freshness |
| Contracts, performance and quality | R-10–R-12, R-15–R-21, T1–T5; preserve last_updated semantics, review migration, CI matrix and branch coverage |
| Native dashboards | UX05; compact next-event card, filtered event list, tasks and status examples |

H-1–H-4 remain hypotheses, not confirmed defects. Assess findings and effort before implementation; do not silently change existing event IDs, status semantics or export freshness.

### Optional separate frontend project

Plan a separate `spond-tracker-card` HACS dashboard repository after the integration's 0.16.0 entity contracts are stable. Start with compact next event, meetup, RSVP, optional GPS navigation, status filters and accessible mobile layout, using only HA-provided data. No independent Spond credentials, network polling or mandatory frontend dependency. Consider a visual editor and task/status views after the basic card works. Native Lovelace examples remain supported without installing it. This is a roadmap, not an implemented card.

### v0.16.0 first block (PR #12)

R-02, R-05, R-13 and R-14: entry isolation, explicit member removal, duplicate account checks and member-scoped snoozes. R-06: ID-qualified keys for same-name tasks in one fetched event; identity across changing duplicate sets remains a limitation. Structural member-name disambiguation (R-01 follow-up) and API client/session lifecycle remain separate work. CI and installed validation pending.

### v0.16.0 API block (PR #13)

Native HTTP client for the used Spond endpoints, based on the pinned SDK request contract. Account-scoped in-memory tokens, entry-local HA-managed session, serialized network operations, bounded read retry on HTTP 401, no automatic task-write retry, sanitized errors and shutdown cleanup. Local synthetic HTTP tests cover response classification and request shape. SDK dependency is retained for legacy error compatibility during this phase; real Spond behavior, minimum HA compatibility and installed release verification remain open. Session creation in discovery remains short-lived. No event-export contract change.

### v0.16.0 diagnostic and configuration block (PR #14)

Native refresh button and separate diagnostic device; enum connection status, last-success timestamp retained during failed polls while loaded, and opt-in event/task counters. Credential selectors, setting descriptions and HACS country metadata updated. Existing member entity identities and export schema preserved. Native options-menu restructuring, localized action exceptions and more granular repair causes remain follow-up work; dashboard cards are a separate block. CI and installed validation pending.

### v0.16.0 quality block (PR #15)

Remove legacy SDK dependency, validate event identifiers at the HTTP boundary, extend strict typing, protect future config versions, avoid member names in migration/removal logs, accept task-write 2xx, add fetch-limit repairs and read-only CI permissions. Preserve event IDs, status semantics, last_updated and existing export shape. The installed PR #14 candidate returned the expected event counts/statuses, manual refresh and export succeeded; token longevity and live writes are unverified. Full HA-version matrix, durable fingerprints, structural identity migration, localized action exceptions and native options menu remain open. No measured performance improvement claimed. CI pending.

### Finalization (PR #17)

Native dashboard examples implemented in PR #16. See [release readiness](RELEASE_READINESS_0.16.0.md) for verified CI evidence and outstanding release gates, and [independent review handoff](CLAUDE_REVIEW_0.16.0.md) for the final review. Deferred architectural work is not marked complete.
