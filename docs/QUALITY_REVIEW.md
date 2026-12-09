# Quality review and development roadmap

Baseline: fork v0.13.2, commit `3fb4831c6f9ede695ee82ecb567e6489a96c782e`. Initial inventory, 2026-12-08. This is a voluntary review of a custom integration, not an official Home Assistant certification or a completed compliance audit. The [54 rules](https://contributors.home-assistant.io/core/quality-scale/rules/) and [custom integration guidance](https://contributors.home-assistant.io/marketplace/guides/integrations/) are the reference. Evidence means a relevant implementation or documentation was observed, not that every acceptance condition has passed. Partial = gaps or verification needed; Review = not sufficiently inspected; Open = missing evidence or known gap; Candidate N/A = applicability must be confirmed. No tier is claimed.

## Bronze (20)

| Rule | Review status | Evidence / next verification |
| --- | --- | --- |
| [action-setup](https://contributors.home-assistant.io/core/quality-scale/action-setup/) | Evidence | __init__.py registers actions in async_setup. |
| [appropriate-polling](https://contributors.home-assistant.io/core/quality-scale/appropriate-polling/) | Partial | const.py, coordinator.py: configurable 30-minute default and night schedule; validate request rate, manual refresh and failure backoff. |
| [brands](https://contributors.home-assistant.io/core/quality-scale/brands/) | Partial | Local brand assets exist; validate custom Marketplace requirements. |
| [common-modules](https://contributors.home-assistant.io/core/quality-scale/common-modules/) | Evidence | Integration separates coordinator, config flow, constants and platforms. |
| [config-flow](https://contributors.home-assistant.io/core/quality-scale/config-flow/) | Evidence | manifest.json and config_flow.py: UI setup. |
| [config-flow-test-coverage](https://contributors.home-assistant.io/core/quality-scale/config-flow-test-coverage/) | Partial | PR #7: config_flow.py 248/256 statements; complete flow coverage not demonstrated. |
| [dependency-transparency](https://contributors.home-assistant.io/core/quality-scale/dependency-transparency/) | Partial | Pinned SDK and successful runtime pip-audit in PR #7; SDK session ownership and upstream API limitations remain review items. |
| [docs-actions](https://contributors.home-assistant.io/core/quality-scale/docs-actions/) | Evidence | README Actions section documents both actions. |
| [docs-conditions](https://contributors.home-assistant.io/core/quality-scale/docs-conditions/) | Candidate N/A | No custom condition platform in component listing; confirm. |
| [docs-high-level-description](https://contributors.home-assistant.io/core/quality-scale/docs-high-level-description/) | Evidence | README introduction and features. |
| [docs-installation-instructions](https://contributors.home-assistant.io/core/quality-scale/docs-installation-instructions/) | Partial | README has HACS and manual instructions; fork links need correction. |
| [docs-removal-instructions](https://contributors.home-assistant.io/core/quality-scale/docs-removal-instructions/) | Open | Verify and document removal, including local automations and downstream calendar caveats. |
| [docs-triggers](https://contributors.home-assistant.io/core/quality-scale/docs-triggers/) | Partial | README documents event bus; no custom trigger module seen. Distinguish event bus from custom trigger rules. |
| [entity-event-setup](https://contributors.home-assistant.io/core/quality-scale/entity-event-setup/) | Review | Inspect listeners, lifecycle and cleanup; CoordinatorEntity used. |
| [entity-unique-id](https://contributors.home-assistant.io/core/quality-scale/entity-unique-id/) | Evidence | calendar.py and sensor.py construct stable IDs from entry/member. |
| [has-entity-name](https://contributors.home-assistant.io/core/quality-scale/has-entity-name/) | Evidence | Calendar and sensor classes set _attr_has_entity_name. |
| [runtime-data](https://contributors.home-assistant.io/core/quality-scale/runtime-data/) | Evidence | __init__.py uses entry.runtime_data; typing and lifecycle still to review. |
| [test-before-configure](https://contributors.home-assistant.io/core/quality-scale/test-before-configure/) | Evidence | config_flow.py validates and discovers before creating entry. |
| [test-before-setup](https://contributors.home-assistant.io/core/quality-scale/test-before-setup/) | Evidence | __init__.py calls async_config_entry_first_refresh before forwarding platforms. |
| [unique-config-entry](https://contributors.home-assistant.io/core/quality-scale/unique-config-entry/) | Partial | config_flow.py checks normalized primary username; review secondary-account duplicates and migrations. |

## Silver (10)

| Rule | Review status | Evidence / next verification |
| --- | --- | --- |
| [action-exceptions](https://contributors.home-assistant.io/core/quality-scale/action-exceptions/) | Partial | __init__.py/coordinator.py raise HA exceptions; review all failure branches and translations. |
| [config-entry-unloading](https://contributors.home-assistant.io/core/quality-scale/config-entry-unloading/) | Evidence | Actual HA setup/reload/unload test passed. |
| [docs-configuration-parameters](https://contributors.home-assistant.io/core/quality-scale/docs-configuration-parameters/) | Partial | README lists options; verify all ranges/defaults. |
| [docs-installation-parameters](https://contributors.home-assistant.io/core/quality-scale/docs-installation-parameters/) | Evidence | README documents credentials/member selection; verify reauth and empty discovery. |
| [entity-unavailable](https://contributors.home-assistant.io/core/quality-scale/entity-unavailable/) | Evidence | Partial/malformed/truncated/conflicting polls rejected; last complete snapshot retained. Coordinator regression tests passed. |
| [integration-owner](https://contributors.home-assistant.io/core/quality-scale/integration-owner/) | Open | Inherited codeowner is upstream author; clarify fork maintenance and issue routing without implying upstream support. |
| [log-when-unavailable](https://contributors.home-assistant.io/core/quality-scale/log-when-unavailable/) | Evidence | Failure/recovery logging and redaction tests; check repeated conflicts in production. |
| [parallel-updates](https://contributors.home-assistant.io/core/quality-scale/parallel-updates/) | Evidence | Calendar and sensor declare PARALLEL_UPDATES = 1; review appropriate value. |
| [reauthentication-flow](https://contributors.home-assistant.io/core/quality-scale/reauthentication-flow/) | Partial | Credential update and unknown-account tests pass; review secondary-account failure recovery. |
| [test-coverage](https://contributors.home-assistant.io/core/quality-scale/test-coverage/) | Verified metric | PR #7: 97.5% statement coverage, 432 passing tests; 95% regression floor added in next PR, pending CI. |

## Gold (21)

| Rule | Review status | Evidence / next verification |
| --- | --- | --- |
| [devices](https://contributors.home-assistant.io/core/quality-scale/devices/) | Evidence | Per-member DeviceInfo in calendar and sensor; test device lifecycle. |
| [diagnostics](https://contributors.home-assistant.io/core/quality-scale/diagnostics/) | Evidence | Aggregate-only diagnostics, 100% statement coverage; installed v0.14.0 diagnostic checked. |
| [discovery](https://contributors.home-assistant.io/core/quality-scale/discovery/) | Candidate N/A | Cloud account requires credentials; no network discovery evident. |
| [discovery-update-info](https://contributors.home-assistant.io/core/quality-scale/discovery-update-info/) | Candidate N/A | No discovery module evident; confirm with discovery rule. |
| [docs-data-update](https://contributors.home-assistant.io/core/quality-scale/docs-data-update/) | Evidence | README documents refresh, polling, export freshness and incomplete responses. |
| [docs-examples](https://contributors.home-assistant.io/core/quality-scale/docs-examples/) | Evidence | README contains example automations and actions. |
| [docs-known-limitations](https://contributors.home-assistant.io/core/quality-scale/docs-known-limitations/) | Partial | README explains fetch horizons/first-name matching; make unofficial API, truncation and stale data explicit. |
| [docs-supported-devices](https://contributors.home-assistant.io/core/quality-scale/docs-supported-devices/) | Partial | README describes Spond accounts/members; clarify supported service rather than hardware. |
| [docs-supported-functions](https://contributors.home-assistant.io/core/quality-scale/docs-supported-functions/) | Evidence | README Features, sensors, calendar and actions. |
| [docs-troubleshooting](https://contributors.home-assistant.io/core/quality-scale/docs-troubleshooting/) | Partial | README troubleshooting section; add Recorder and stale-export scenarios. |
| [docs-use-cases](https://contributors.home-assistant.io/core/quality-scale/docs-use-cases/) | Evidence | README use cases. |
| [dynamic-devices](https://contributors.home-assistant.io/core/quality-scale/dynamic-devices/) | Partial | Options allow member management; review discovery of newly added members. |
| [entity-category](https://contributors.home-assistant.io/core/quality-scale/entity-category/) | Review | Review sensor roles; do not change existing entity IDs or defaults without migration plan. |
| [entity-device-class](https://contributors.home-assistant.io/core/quality-scale/entity-device-class/) | Review | Check whether event/task counts have applicable classes; no assumption. |
| [entity-disabled-by-default](https://contributors.home-assistant.io/core/quality-scale/entity-disabled-by-default/) | Review | Only disable genuinely nonessential entities; preserve compatibility. |
| [entity-translations](https://contributors.home-assistant.io/core/quality-scale/entity-translations/) | Evidence | English, Norwegian and German UI/runtime translations; key and placeholder checks passed. |
| [exception-translations](https://contributors.home-assistant.io/core/quality-scale/exception-translations/) | Open | Review hard-coded user-facing exceptions in coordinator and __init__.py. |
| [icon-translations](https://contributors.home-assistant.io/core/quality-scale/icon-translations/) | Partial | icons.json exists; validate all relevant keys. |
| [reconfiguration-flow](https://contributors.home-assistant.io/core/quality-scale/reconfiguration-flow/) | Evidence | Tests for credential update, unknown account and connection failures passed. |
| [repair-issues](https://contributors.home-assistant.io/core/quality-scale/repair-issues/) | Partial | Coordinator creates cannot_connect repair issue after failures; review recovery and partial account states. |
| [stale-devices](https://contributors.home-assistant.io/core/quality-scale/stale-devices/) | Partial | config_flow.py removes deselected member entities/devices; verify cleanup and no removal on transient absence. |

## Platinum (3)

| Rule | Review status | Evidence / next verification |
| --- | --- | --- |
| [async-dependency](https://contributors.home-assistant.io/core/quality-scale/async-dependency/) | Partial | spond library is awaited; inspect library blocking operations and session lifetime. |
| [inject-websession](https://contributors.home-assistant.io/core/quality-scale/inject-websession/) | Open | Coordinator creates Spond client and closes its session per poll; investigate supported injection before changing. |
| [strict-typing](https://contributors.home-assistant.io/core/quality-scale/strict-typing/) | Partial | Strict mypy gate for constants and translation module introduced; integration-wide strict typing not achieved. |

## Consolidated roadmap

- **0.13.3 — Quality Foundation:** transparent manifest, audit inventory, fork-specific documentation, HACS/Hassfest validation and measured coverage. Record a baseline before enabling thresholds. Verify supported minimum HA and current HA versions.
- **0.14.0 — Reliability & Privacy:** preserve the existing entity IDs and all_events schema; verify actual Recorder exclusion, refresh behavior, partial-account failures, deduplication and conflicting RSVP states, malformed GPS, diagnostics/log redaction, and API error handling. Absence from a bounded or incomplete fetch never proves cancellation. Cover setup/unload/reload and unavailable-to-recovered lifecycle.
- **0.15.0 — Quality & Usability:** complete remaining applicable rule evidence, German localization, documentation, strict typing and dependency/security checks, independent review and end-to-end testing. Release only after relevant checks pass; no official tier claim.

## Release gates

No regressions in stable entity IDs, Spond UIDs, current attributes, calendar times, or export data. Each new bug fix needs an appropriate test; CI checks must pass. Test actual HA installation and downstream export separately from unit tests. Do not send changes upstream without approval. Use multiple PRs if useful but avoid unnecessary HACS releases.

## First Hassfest findings (0.13.3)

- Minimum HA version belongs in `hacs.json`, not in the integration manifest; the existing 2026.3.0 minimum is retained.
- Custom runtime calendar strings are now stored in `calendar_translations/`, separate from HA's translation schema. The runtime loader retains its combined dictionary contract, with parity and preservation tests.
- UI-only setup is declared using `cv.config_entry_only_config_schema(DOMAIN)`.
- The fork-specific issue tracker URL is required by HACS; enable Issues on the fork before treating it as a working support link.

These fixes require a new CI run and an installed integration smoke test before the findings can be marked verified.

## 0.14.0 implementation evidence — pending CI and installation checks

- Q01: reject partial, malformed and ceiling-limited snapshots before publishing a new timestamp or event differences; test preservation and recovery. This intentionally prioritizes consistency over partial availability.
- Q02: aggregate-only diagnostics and sanitized poll/task response errors; privacy tests. Full config-flow logging review remains open.
- Q03: classify typed SDK and HTTP authentication errors with a narrow fallback matching the pinned SDK response prefix; test positive and negative cases.
- Q04: regression test real HA entity setup, update action dispatch, reload and unload; document refresh debounce and separate export freshness. Actual live API refresh still needs installation verification.
- Q05: invalid GPS pairs omitted, valid pairs retained; regression coverage. Actual Recorder database integration test remains open.
- Q06: avoid duplicate account warnings while unavailable and retain recovery messages.
- Baseline coverage: 905/1080 statements (83.8%) from the 0.13.3 CI report. New coverage must be measured after CI; no claim of Silver or Gold compliance.
- Remaining: full Recorder integration test, additional lifecycle/migration and Config Flow coverage, cross-account conflicting RSVP policy, shared HTTP-session support, strict typing and end-to-end live installation checks.

## 0.14.0 verified baseline

- 364 passing tests; five CI checks passed on the release PR; statement coverage 970/1101 (88.1%).
- Installed on HA 2026.12.0: existing event sensor ID, 17 fetched events, 16 GPS pairs, no unknown statuses, successful manual refresh and aggregate-only diagnostic data confirmed. Downstream export and prolonged failure/Recorder monitoring were not independently verified.

## 0.15.0 — first development block (CI verified, installation pending)

- German UI and runtime calendar translations, language fallback, complete key and placeholder checks.
- Account identity validation before credential updates; preserve members after partial discovery during account removal. Reduce personal information in configuration-flow logs.
- Exclude task details from Recorder history while preserving live attributes. Add real in-memory Recorder history test for both sensors and payloads above 16 KiB, alongside existing unit-level tests.
- Expand configuration flow, SDK response, migration and HA service-routing tests. Sync source strings with shipped English translations.
- Release notes and user documentation updated. PR #6: all five checks passed; 411 tests, 1032/1106 statements covered (93.3%). The real Recorder history test passed in CI. Installation testing is still pending.
- Still open: conservative conflict resolution for contradictory RSVP values across accounts, full typing strategy, dependency/security audit, coverage gaps, full Quality Scale reassessment and independent review. Finish these before deciding the final release scope.

## 0.15.0 — second development block (CI verified)

- Event response conflicts: reject the entire poll when duplicate exported event records disagree on RSVP status, independent of fetch/account order; retain last successful data and suppress changes until recovery. This deliberately sacrifices temporary availability to protect downstream cancellation logic. Task-only records filtered from the calendar are not compared. First-name identity collisions remain a documented limitation; task response deduplication is not redesigned.
- Calendar presentation: reject malformed, naive or non-increasing timestamps before range comparisons; ignore malformed optional meet-up and invitation times. Raw live export attributes are not modified by the calendar presentation layer. Add tests for date boundaries, task descriptions, translation fallback, conflict recovery and cancellation notifications.
- Dependency audit: existing Dependabot configuration retained. CI now extracts actual runtime requirements from manifest.json and audits the resolved dependency tree with PyPA pip-audit (official action pinned to a commit). The resolved standalone environment may differ from dependencies provided by Home Assistant; this is not a full HA environment or source-code security audit.
- PR #7: six checks passed, including dependency audit; 432 tests, 1085/1113 statements (97.5%). Calendar statement coverage 100%. Independent review and installation testing remain pending.

## 0.15.0 — quality gates and independent review

- Coverage floor: 95% statement coverage enforced by CI. This is a regression guard, not a proof of complete behavior coverage.
- Initial strict mypy scope: const.py and spond_i18n.py. JSON casts are trusted boundaries, not runtime schema validation. Full integration-wide strict typing remains open; do not claim Platinum.
- Updated evidence for rules directly supported by completed CI and installation checks; remaining rows retain their prior provisional status. Independent rule-by-rule verification is still required.
- Review handoff: docs/CLAUDE_REVIEW.md. Complete independent review before final release; prioritize correctness and compatibility over cosmetic changes.
- 0.16.0: UI/UX and review findings, with native HA dashboard examples, clearer configuration, freshness and status visibility, accessible mobile layout and optional enhancements. Preserve existing entity IDs, raw export contract and default behavior.
