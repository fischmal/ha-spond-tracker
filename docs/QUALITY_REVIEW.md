# Quality review and development roadmap

Baseline: fork v0.13.2, commit `3fb4831c6f9ede695ee82ecb567e6489a96c782e`. Initial inventory, 2026-12-08; matrix reassessed on 2026-12-09 using the verified PR #7 and PR #8 CI results. This is a voluntary review of a custom integration, not an official Home Assistant certification or a completed compliance audit. The [54 rules](https://contributors.home-assistant.io/core/quality-scale/rules/) and [custom integration guidance](https://contributors.home-assistant.io/marketplace/guides/integrations/) are the reference. Evidence means a relevant implementation or documentation was observed, not that every acceptance condition has passed. Pending CI = implementation awaiting validation; Partial = gaps or verification needed; Review = not sufficiently inspected; Open = missing evidence or known gap; Candidate N/A = applicability must be confirmed. No tier is claimed.

## Bronze (20)

| Rule | Current assessment (0.15.0) | Evidence / next verification |
| --- | --- | --- |
| [action-setup](https://contributors.home-assistant.io/core/quality-scale/action-setup/) | Evidence | Both actions registered once in async_setup; lifecycle test dispatches them through HA. |
| [appropriate-polling](https://contributors.home-assistant.io/core/quality-scale/appropriate-polling/) | Partial | Configurable 5–1440 min and night interval; live manual refresh verified on 0.14.0. Backoff and SDK request budget still need review. |
| [brands](https://contributors.home-assistant.io/core/quality-scale/brands/) | Evidence | Fork local brand assets and passing HACS validation; Core brand submission not applicable. |
| [common-modules](https://contributors.home-assistant.io/core/quality-scale/common-modules/) | Evidence | Coordinator, constants, platform and helpers separated. |
| [config-flow](https://contributors.home-assistant.io/core/quality-scale/config-flow/) | Partial | UI setup, credentials/member selection and options exist. Missing field descriptions and zero-member UX require review. |
| [config-flow-test-coverage](https://contributors.home-assistant.io/core/quality-scale/config-flow-test-coverage/) | Partial | PR #8: 256/256 statements (100%); recovery and device cleanup tests passed. Independent review of flow behavior and unique-ID assertions still required. |
| [dependency-transparency](https://contributors.home-assistant.io/core/quality-scale/dependency-transparency/) | Partial | Manifest pins spond 1.2.1; README names unofficial library; runtime dependency audit passed in PR #7. Inspect API provenance and typed SDK support. |
| [docs-actions](https://contributors.home-assistant.io/core/quality-scale/docs-actions/) | Evidence | README Actions documents respond and snooze. |
| [docs-conditions](https://contributors.home-assistant.io/core/quality-scale/docs-conditions/) | Candidate N/A | No integration-specific condition platform. |
| [docs-high-level-description](https://contributors.home-assistant.io/core/quality-scale/docs-high-level-description/) | Evidence | README introduction and features. |
| [docs-installation-instructions](https://contributors.home-assistant.io/core/quality-scale/docs-installation-instructions/) | Evidence | README HACS and manual instructions, minimum HA version; actual 0.14.0 install verified. |
| [docs-removal-instructions](https://contributors.home-assistant.io/core/quality-scale/docs-removal-instructions/) | Evidence | README removal expanded with HACS and external calendar cleanup caveats; live removal not tested. |
| [docs-triggers](https://contributors.home-assistant.io/core/quality-scale/docs-triggers/) | Partial | README documents poll-based HA events; no custom trigger module. Review applicability. |
| [entity-event-setup](https://contributors.home-assistant.io/core/quality-scale/entity-event-setup/) | Evidence | CoordinatorEntity listener lifecycle and reload/unload exercised in test_lifecycle.py. |
| [entity-unique-id](https://contributors.home-assistant.io/core/quality-scale/entity-unique-id/) | Evidence | Stable entry/member/suffix generation and reload test; first-name collision limitation remains. |
| [has-entity-name](https://contributors.home-assistant.io/core/quality-scale/has-entity-name/) | Evidence | Sensor/calendar classes and naming tests. |
| [runtime-data](https://contributors.home-assistant.io/core/quality-scale/runtime-data/) | Evidence | Entry.runtime_data used; typed ConfigEntry still open. |
| [test-before-configure](https://contributors.home-assistant.io/core/quality-scale/test-before-configure/) | Evidence | Config flow validates credentials and event discovery; mock SDK response tests. |
| [test-before-setup](https://contributors.home-assistant.io/core/quality-scale/test-before-setup/) | Evidence | First coordinator refresh precedes forwarding platforms; lifecycle test. |
| [unique-config-entry](https://contributors.home-assistant.io/core/quality-scale/unique-config-entry/) | Partial | Primary account unique ID lowercased; secondary-account duplicate/normalization across entries needs review. |

## Silver (10)

| Rule | Current assessment (0.15.0) | Evidence / next verification |
| --- | --- | --- |
| [action-exceptions](https://contributors.home-assistant.io/core/quality-scale/action-exceptions/) | Partial | HA exceptions and task action tests; user-facing messages still mostly hard-coded. |
| [config-entry-unloading](https://contributors.home-assistant.io/core/quality-scale/config-entry-unloading/) | Evidence | Actual setup/reload/unload test in CI; inspect pending delayed storage writes independently. |
| [docs-configuration-parameters](https://contributors.home-assistant.io/core/quality-scale/docs-configuration-parameters/) | Partial | README lists configurable options and defaults; ranges and field-level descriptions to complete. |
| [docs-installation-parameters](https://contributors.home-assistant.io/core/quality-scale/docs-installation-parameters/) | Evidence | README prerequisites, credentials and member selection; zero-member guidance could improve. |
| [entity-unavailable](https://contributors.home-assistant.io/core/quality-scale/entity-unavailable/) | Evidence | Failed, partial, malformed, truncated or contradictory polls retain previous coordinator data, mark unavailable; recovery regression tests. |
| [integration-owner](https://contributors.home-assistant.io/core/quality-scale/integration-owner/) | Evidence | Fork owner declared in manifest; upstream attribution and support routing preserved. PR #8 HACS and Hassfest passed. |
| [log-when-unavailable](https://contributors.home-assistant.io/core/quality-scale/log-when-unavailable/) | Evidence | Availability transitions and recovery logs; tests for sensitive response suppression. Full log privacy review still needed. |
| [parallel-updates](https://contributors.home-assistant.io/core/quality-scale/parallel-updates/) | Evidence | Both platforms declare PARALLEL_UPDATES = 1; review read-only setting appropriateness. |
| [reauthentication-flow](https://contributors.home-assistant.io/core/quality-scale/reauthentication-flow/) | Partial | Reauth and account identity tests; partial-account auth policy and recovery need review. |
| [test-coverage](https://contributors.home-assistant.io/core/quality-scale/test-coverage/) | Verified metric | PR #8: 1111/1128 = 98.49% total; every module exceeds 95%. Overall CI floor 95% passes. Quantitative statement coverage verified; behavior coverage remains subject to review. |

## Gold (21)

| Rule | Current assessment (0.15.0) | Evidence / next verification |
| --- | --- | --- |
| [devices](https://contributors.home-assistant.io/core/quality-scale/devices/) | Evidence | Per-member DeviceInfo; real lifecycle and naming tests; cleanup test added. |
| [diagnostics](https://contributors.home-assistant.io/core/quality-scale/diagnostics/) | Evidence | Aggregate-only diagnostics, 100% statement coverage and installed 0.14.0 output checked. |
| [discovery](https://contributors.home-assistant.io/core/quality-scale/discovery/) | Candidate N/A | Cloud service requires credentials; no supported automatic discovery identified. |
| [discovery-update-info](https://contributors.home-assistant.io/core/quality-scale/discovery-update-info/) | Candidate N/A | No discovery module; confirm with rule. |
| [docs-data-update](https://contributors.home-assistant.io/core/quality-scale/docs-data-update/) | Evidence | README corrected fetch windows, ceiling, availability, manual refresh and conflict policy. |
| [docs-examples](https://contributors.home-assistant.io/core/quality-scale/docs-examples/) | Evidence | README contains example automations and task actions. |
| [docs-known-limitations](https://contributors.home-assistant.io/core/quality-scale/docs-known-limitations/) | Evidence | First-name collisions, event-based discovery, fetch windows and unofficial API documented. |
| [docs-supported-devices](https://contributors.home-assistant.io/core/quality-scale/docs-supported-devices/) | Partial | README describes Spond service/accounts; clarify supported variants and restrictions. |
| [docs-supported-functions](https://contributors.home-assistant.io/core/quality-scale/docs-supported-functions/) | Evidence | README calendar, sensors, event bus and task actions. |
| [docs-troubleshooting](https://contributors.home-assistant.io/core/quality-scale/docs-troubleshooting/) | Evidence | README availability, polling, Recorder and diagnostics guidance; expand actionable repair details in 0.16.0. |
| [docs-use-cases](https://contributors.home-assistant.io/core/quality-scale/docs-use-cases/) | Evidence | README household use cases and examples. |
| [dynamic-devices](https://contributors.home-assistant.io/core/quality-scale/dynamic-devices/) | Partial | Manual member management supports newly discovered members; automatic dynamic creation not established. |
| [entity-category](https://contributors.home-assistant.io/core/quality-scale/entity-category/) | Review | Existing counts are functional; plan optional diagnostic entities for 0.16.0. |
| [entity-device-class](https://contributors.home-assistant.io/core/quality-scale/entity-device-class/) | Review | Assess applicability to count sensors and future timestamp diagnostics. |
| [entity-disabled-by-default](https://contributors.home-assistant.io/core/quality-scale/entity-disabled-by-default/) | Review | No defaults changed to preserve existing automations; assess optional diagnostics in 0.16.0. |
| [entity-translations](https://contributors.home-assistant.io/core/quality-scale/entity-translations/) | Evidence | English, German and Norwegian; all 96 string keys per language and placeholders tested. |
| [exception-translations](https://contributors.home-assistant.io/core/quality-scale/exception-translations/) | Open | Localize remaining user-facing service and repair errors in 0.16.0. |
| [icon-translations](https://contributors.home-assistant.io/core/quality-scale/icon-translations/) | Evidence | icons.json defines both sensor icons; Hassfest passed. |
| [reconfiguration-flow](https://contributors.home-assistant.io/core/quality-scale/reconfiguration-flow/) | Partial | Account identity validation and error paths tested; full recovery paths remain to verify. |
| [repair-issues](https://contributors.home-assistant.io/core/quality-scale/repair-issues/) | Partial | Repair issue after repeated failures, removed on recovery; differentiate causes and per-entry behavior. |
| [stale-devices](https://contributors.home-assistant.io/core/quality-scale/stale-devices/) | Partial | Deselection and partial rediscovery protected; device cleanup test added. Absence from bounded discovery is not proof of stale device. |

## Platinum (3)

| Rule | Current assessment (0.15.0) | Evidence / next verification |
| --- | --- | --- |
| [async-dependency](https://contributors.home-assistant.io/core/quality-scale/async-dependency/) | Partial | Async SDK calls; audit blocking operations and lifecycle in independent review. |
| [inject-websession](https://contributors.home-assistant.io/core/quality-scale/inject-websession/) | Open | SDK client opens/closes its session; assess safe injection support before changing. |
| [strict-typing](https://contributors.home-assistant.io/core/quality-scale/strict-typing/) | Partial | Typed normalized records and strict mypy for pure helpers and localization added; HA-facing integration and third-party SDK not fully typed. |

## Consolidated roadmap

- **0.13.3 — Quality Foundation:** transparent manifest, audit inventory, fork-specific documentation, HACS/Hassfest validation and measured coverage. Record a baseline before enabling thresholds. Verify supported minimum HA and current HA versions.
- **0.14.0 — Reliability & Privacy:** preserve the existing entity IDs and all_events schema; verify actual Recorder exclusion, refresh behavior, partial-account failures, deduplication and conflicting RSVP states, malformed GPS, diagnostics/log redaction, and API error handling. Absence from a bounded or incomplete fetch never proves cancellation. Cover setup/unload/reload and unavailable-to-recovered lifecycle.
- **0.15.0 — Quality & Usability:** German localization, documentation, incremental typing, dependency/security checks, independent review and end-to-end testing. Critical review findings before release; remaining usability work in 0.16.0. Release only after relevant checks pass; no official tier claim.

- **0.16.0 — UX & Observability:** native Home Assistant controls, status/freshness diagnostics, clearer options and repairs, accessibility and dashboard examples. Include non-critical review findings, preserve all existing IDs and export contracts.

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
- PR #7: 432 tests and six checks passed. Independent review and installed integration tests remain open. No official quality tier claimed.

## 0.15.0 — second block verified; technical finalization scope

PR #7 merged: 432 tests passed, all six CI jobs passed (including runtime dependency audit). Statement coverage 1085/1113 = 97.48%. Calendar 182/182; coordinator 192/196; config flow 248/256; __init__ 66/71. See https://github.com/fischmal/ha-spond-tracker/actions/runs/48265123613/job/148168461922 .

The official [test coverage rule](https://contributors.home-assistant.io/core/quality-scale/test-coverage/) requires >95% in **every** module, not just overall. [Bronze config flow rule](https://contributors.home-assistant.io/core/quality-scale/config-flow-test-coverage/) requires 100% and recovery tests. The finalization branch adds an overall 95% floor, account recovery/device lifecycle tests and strict mypy scoped to two pure modules. Typed SDK boundary records remain dictionaries at runtime; raw heterogeneous JSON explicitly uses Any. The [Platinum typing rule](https://contributors.home-assistant.io/core/quality-scale/strict-typing/) additionally requires a typed dependency and full integration checking; it is not met by this scoped implementation.

The 54-rule matrix above records the earlier evidence inventory, not a certification. Independent review was completed after PR #9; see the subsequent release-block evidence below. See [review and UX roadmap](REVIEW_AND_UX_ROADMAP.md).

## 0.15.0 — finalization verified (PR #8)

- Merged commit `6b8d475ff428a358ffa9811aead65898f606ebc6`; all seven PR checks passed, 436 tests and 1111/1128 statements covered (98.49%). All ten measured modules exceed 95%; config_flow.py and calendar.py achieve 100% statement coverage. The 95% overall regression floor passed; it is not a per-module gate.
- Strict mypy passed for spond_helpers.py and spond_i18n.py. Full HA-facing and SDK typing, branch coverage and independent behavioral review are still open. No official tier is claimed.
- Regression test verifies malformed task names do not break deterministic fingerprints. No new runtime changes in the review-only PR.
- CI evidence: https://github.com/fischmal/ha-spond-tracker/actions/jobs/148180500885 (pytest job ID 148180500885). See the [independent review handoff](CLAUDE_REVIEW.md) and [v0.16.0 roadmap](REVIEW_AND_UX_ROADMAP.md). Freeze the final merged candidate commit before review; release and installation remain pending.

## 0.15.0 — independent review and release fixes (PR #10)

- Independent review examined main commit 48e1bd5a0e59ec35abbbc9e4b36dd7ce7ab881f7. Reviewer reported 436 tests, 98.49% statement and 97.70% branch-inclusive coverage, with 87 full-package strict typing errors. These measurements refer to the reviewed pre-fix commit, not the current candidate.
- PR #10 merged at 3b69690deaaa2192360fac26e63364c62eb58c68. Verified all seven CI checks, 441 tests and 1150/1169 statements (98.37%). All ten measured modules exceed 95%; calendar and config flow have 100% statement coverage. Pytest job 148211809500.
- R-01: member-ID-aware RSVP collision handling, per-entry localized repair and suppression of ambiguous task assignments. Same-member conflicts still fail closed.
- R-03/R-04: three consecutive classified auth failures for any account trigger reauth; transient SDK misclassification remains possible.
- R-08: explicit 60-second API timeout per operation/account.
- R-05: bounded-discovery removal warning documented; structural fix remains open.
- R-07/R-16: installed HA/export validation remains a release gate; synthetic HA state-transition tests do not prove external Google Sheets/Calendar behavior. R-17: documentation and blueprint corrections in release-readiness PR.
- Remaining review findings, integration-wide typing and UX improvements are tracked in REVIEW_AND_UX_ROADMAP.md. No official quality tier claimed.

## v0.16.0 evidence update (after PR #16)

The earlier rule matrix is historical, not a current certification. Native HTTP replaces the SDK; HA-managed entry transport, scoped repairs, refresh button, timestamp/enum diagnostic sensors, optional counters, account selectors and native dashboard examples are implemented. Strict typing covers four modules. The baseline CI passed 484 tests with 97.59% statement coverage; initialization is 88.04% and config flow 98.80%. See [release readiness](RELEASE_READINESS_0.16.0.md) for remaining gaps; no quality tier is claimed.
