# Quality review and development roadmap

Baseline: fork v0.13.2, commit `3fb4831c6f9ede695ee82ecb567e6489a96c782e`. Initial inventory, 2026-12-08; matrix updated on 2026-12-11 using the independent review of commit `b469a94` and proposed PR #27 changes. Earlier implementation evidence below is historical. This is a voluntary review of a custom integration, not an official Home Assistant certification or a completed compliance audit. The [54 rules](https://contributors.home-assistant.io/core/quality-scale/rules/) and [custom integration guidance](https://contributors.home-assistant.io/marketplace/guides/integrations/) are the reference. Evidence means a relevant implementation or documentation was observed, not that every acceptance condition has passed. Pending CI = implementation awaiting validation; Partial = gaps or verification needed; Review = not sufficiently inspected; Open = missing evidence or known gap; Candidate N/A = applicability must be confirmed. No tier is claimed.

## Bronze (20)

| Rule | Current assessment (0.17.0 candidate) | Evidence / next verification |
| --- | --- | --- |
| [action-setup](https://contributors.home-assistant.io/core/quality-scale/action-setup/) | Evidence | Both actions registered once in async_setup; lifecycle test dispatches them through HA. |
| [appropriate-polling](https://contributors.home-assistant.io/core/quality-scale/appropriate-polling/) | Partial | Configurable polling and night interval, native client reuses tokens; Retry-After handling remains open. |
| [brands](https://contributors.home-assistant.io/core/quality-scale/brands/) | Evidence | Fork local brand assets and passing HACS validation; Core brand submission not applicable. |
| [common-modules](https://contributors.home-assistant.io/core/quality-scale/common-modules/) | Evidence | Native HTTP client, error classifier, coordinator, helpers and entry diagnostics separated. |
| [config-flow](https://contributors.home-assistant.io/core/quality-scale/config-flow/) | Partial | Masked password and account selectors, option descriptions; initial field descriptions and menu UX remain open. |
| [config-flow-test-coverage](https://contributors.home-assistant.io/core/quality-scale/config-flow-test-coverage/) | Evidence | #27 measured 100% statement coverage (250/250); 99.68% branch-inclusive. |
| [dependency-transparency](https://contributors.home-assistant.io/core/quality-scale/dependency-transparency/) | Evidence | No additional runtime requirements; native aiohttp client implements the former SDK request contract. |
| [docs-actions](https://contributors.home-assistant.io/core/quality-scale/docs-actions/) | Evidence | README Actions documents respond and snooze. |
| [docs-conditions](https://contributors.home-assistant.io/core/quality-scale/docs-conditions/) | Candidate N/A | No integration-specific condition platform. |
| [docs-high-level-description](https://contributors.home-assistant.io/core/quality-scale/docs-high-level-description/) | Evidence | README introduction and features. |
| [docs-installation-instructions](https://contributors.home-assistant.io/core/quality-scale/docs-installation-instructions/) | Evidence | README HACS and manual instructions, minimum HA version; actual 0.14.0 install verified. |
| [docs-removal-instructions](https://contributors.home-assistant.io/core/quality-scale/docs-removal-instructions/) | Evidence | README removal expanded with HACS and external calendar cleanup caveats; live removal not tested. |
| [docs-triggers](https://contributors.home-assistant.io/core/quality-scale/docs-triggers/) | Candidate N/A | No custom trigger platform; poll-based HA events documented. |
| [entity-event-setup](https://contributors.home-assistant.io/core/quality-scale/entity-event-setup/) | Evidence | CoordinatorEntity listener lifecycle and reload/unload exercised in test_lifecycle.py. |
| [entity-unique-id](https://contributors.home-assistant.io/core/quality-scale/entity-unique-id/) | Evidence | Stable entry/member/suffix generation and reload test; first-name collision limitation remains. |
| [has-entity-name](https://contributors.home-assistant.io/core/quality-scale/has-entity-name/) | Evidence | Sensor/calendar classes and naming tests. |
| [runtime-data](https://contributors.home-assistant.io/core/quality-scale/runtime-data/) | Evidence | Typed SpondConfigEntry and shared runtime coordinator (#23). |
| [test-before-configure](https://contributors.home-assistant.io/core/quality-scale/test-before-configure/) | Evidence | Credential validation and event discovery tested with mocked native client. |
| [test-before-setup](https://contributors.home-assistant.io/core/quality-scale/test-before-setup/) | Evidence | First coordinator refresh precedes forwarding platforms; lifecycle test. |
| [unique-config-entry](https://contributors.home-assistant.io/core/quality-scale/unique-config-entry/) | Evidence | Account duplicate checks across entries using casefold. |

## Silver (10)

| Rule | Current assessment (0.17.0 candidate) | Evidence / next verification |
| --- | --- | --- |
| [action-exceptions](https://contributors.home-assistant.io/core/quality-scale/action-exceptions/) | Evidence | Localized HA action exceptions and regression tests (#22). |
| [config-entry-unloading](https://contributors.home-assistant.io/core/quality-scale/config-entry-unloading/) | Evidence | Actual setup/reload/unload test in CI; inspect pending delayed storage writes independently. |
| [docs-configuration-parameters](https://contributors.home-assistant.io/core/quality-scale/docs-configuration-parameters/) | Partial | README lists configurable options and defaults; ranges and field-level descriptions to complete. |
| [docs-installation-parameters](https://contributors.home-assistant.io/core/quality-scale/docs-installation-parameters/) | Evidence | README prerequisites, credentials and member selection; zero-member guidance could improve. |
| [entity-unavailable](https://contributors.home-assistant.io/core/quality-scale/entity-unavailable/) | Evidence | Failed, partial, malformed, truncated or contradictory polls retain previous coordinator data, mark unavailable; recovery regression tests. |
| [integration-owner](https://contributors.home-assistant.io/core/quality-scale/integration-owner/) | Evidence | Fork owner declared in manifest; upstream attribution and support routing preserved. PR #8 HACS and Hassfest passed. |
| [log-when-unavailable](https://contributors.home-assistant.io/core/quality-scale/log-when-unavailable/) | Partial | Availability and recovery logging tested; duplicate logging remains. |
| [parallel-updates](https://contributors.home-assistant.io/core/quality-scale/parallel-updates/) | Evidence | Read-only platforms declare PARALLEL_UPDATES = 0. |
| [reauthentication-flow](https://contributors.home-assistant.io/core/quality-scale/reauthentication-flow/) | Evidence | Repeated auth failures including secondary accounts initiate reauth; incorrect-password UI check reported successful by maintainer. |
| [test-coverage](https://contributors.home-assistant.io/core/quality-scale/test-coverage/) | Evidence | #27: 1374/1392 statements (98.71%); every measured module above 95% statements. |

## Gold (21)

| Rule | Current assessment (0.17.0 candidate) | Evidence / next verification |
| --- | --- | --- |
| [devices](https://contributors.home-assistant.io/core/quality-scale/devices/) | Evidence | Per-member DeviceInfo; real lifecycle and naming tests; cleanup test added. |
| [diagnostics](https://contributors.home-assistant.io/core/quality-scale/diagnostics/) | Evidence | Aggregate-only diagnostics, 100% statement coverage and installed 0.14.0 output checked. |
| [discovery](https://contributors.home-assistant.io/core/quality-scale/discovery/) | Candidate N/A | Cloud service requires credentials; no supported automatic discovery identified. |
| [discovery-update-info](https://contributors.home-assistant.io/core/quality-scale/discovery-update-info/) | Candidate N/A | No discovery module; confirm with rule. |
| [docs-data-update](https://contributors.home-assistant.io/core/quality-scale/docs-data-update/) | Evidence | snapshot_missing and restart baseline documented; golden comparison confirmed no cancellation inference. |
| [docs-examples](https://contributors.home-assistant.io/core/quality-scale/docs-examples/) | Evidence | README contains example automations and task actions. |
| [docs-known-limitations](https://contributors.home-assistant.io/core/quality-scale/docs-known-limitations/) | Evidence | First-name collisions, event-based discovery, fetch windows and unofficial API documented. |
| [docs-supported-devices](https://contributors.home-assistant.io/core/quality-scale/docs-supported-devices/) | Candidate N/A | Cloud service, no hardware device model. |
| [docs-supported-functions](https://contributors.home-assistant.io/core/quality-scale/docs-supported-functions/) | Evidence | README calendar, sensors, event bus and task actions. |
| [docs-troubleshooting](https://contributors.home-assistant.io/core/quality-scale/docs-troubleshooting/) | Evidence | Repairs and entry diagnostics documented. |
| [docs-use-cases](https://contributors.home-assistant.io/core/quality-scale/docs-use-cases/) | Evidence | README household use cases and examples. |
| [dynamic-devices](https://contributors.home-assistant.io/core/quality-scale/dynamic-devices/) | Intentional deviation | Explicit member selection; bounded discovery cannot prove membership. |
| [entity-category](https://contributors.home-assistant.io/core/quality-scale/entity-category/) | Evidence | Diagnostic and configuration categories assigned. |
| [entity-device-class](https://contributors.home-assistant.io/core/quality-scale/entity-device-class/) | Evidence | Timestamp and enum classes for entry diagnostics. |
| [entity-disabled-by-default](https://contributors.home-assistant.io/core/quality-scale/entity-disabled-by-default/) | Evidence | Optional aggregate counters disabled by default. |
| [entity-translations](https://contributors.home-assistant.io/core/quality-scale/entity-translations/) | Evidence | DE/EN/NB parity: 102 HA string keys in b469a94 review; #27 adds two lifecycle keys. |
| [exception-translations](https://contributors.home-assistant.io/core/quality-scale/exception-translations/) | Evidence | Actions and coordinator lifecycle exceptions localized; #27 CI passed. |
| [icon-translations](https://contributors.home-assistant.io/core/quality-scale/icon-translations/) | Evidence | State-dependent entity and action icons; #27 CI passed; live rendering pending. |
| [reconfiguration-flow](https://contributors.home-assistant.io/core/quality-scale/reconfiguration-flow/) | Partial | Account identity validation and error paths tested; full recovery paths remain to verify. |
| [repair-issues](https://contributors.home-assistant.io/core/quality-scale/repair-issues/) | Evidence | Entry-scoped connection, fetch-limit and collision repairs; real-world auth behavior remains open. |
| [stale-devices](https://contributors.home-assistant.io/core/quality-scale/stale-devices/) | Partial / intentional deviation | Explicit deselection and cleanup tested; absence from bounded discovery is not proof of stale device. |

## Platinum (3)

| Rule | Current assessment (0.17.0 candidate) | Evidence / next verification |
| --- | --- | --- |
| [async-dependency](https://contributors.home-assistant.io/core/quality-scale/async-dependency/) | Evidence | Native asynchronous aiohttp client; external SDK removed. |
| [inject-websession](https://contributors.home-assistant.io/core/quality-scale/inject-websession/) | Evidence | Runtime uses HA-managed connector with entry-owned session; discovery borrows shared HA session; cookie isolation remains L-01. |
| [strict-typing](https://contributors.home-assistant.io/core/quality-scale/strict-typing/) | Evidence | Mandatory full-package strict mypy passed in #27, zero errors in 15 modules. |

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

## 0.16.0 independent review (2026-12-10)

- Claude reported 485 passing tests on HA 2026.3.1, 2026.9.1 and 2026.10.4; 98.03% statement and 97.15% branch coverage on 2026.9.1. Ten independent synthetic reproductions passed, including tests documenting known open behavior.
- Conditional GO: no critical/high findings; release mechanism and live authentication/installation/export checks remain gates. No official quality tier claimed.
- Follow-up work: client/lifecycle hardening, tests and CI matrix, stable task identity and restart-safe events, UX/localization/privacy, incremental strict typing. Preserve export compatibility and never infer cancellation from missing events.
- See [release readiness](RELEASE_READINESS_0.16.0.md) for gates and publication procedure.

## Typed configuration entry (PR #23)

- A shared `SpondConfigEntry` alias binds `ConfigEntry` to `SpondDataUpdateCoordinator`.
- Setup, unload, migration, coordinator, platform setup, diagnostics and options-flow entry annotations use that alias; action target resolution narrows the entry after validating its domain and loaded state.
- Runtime storage, configuration version, entity identifiers and export schema are unchanged. This addresses the remaining typed-entry requirement of `runtime-data`, subject to CI and final quality review.
- Strict mypy includes the new models module; integration-wide strict typing remains open. Historical coverage and typing measurements above are not updated until new results are available.


## v0.17.0 candidate reassessment (2026-12-11)

Measured baseline: PR #25 head `b03db7a5bb1982b801c96a5f2b68b1a313dd0dff`,
[Lint CI](https://github.com/fischmal/ha-spond-tracker/actions/runs/48741721251).
493 tests passed on each of HA 2026.3.1, 2026.9.1 and 2026.10.4.
Statement coverage 98.42% (1370/1392), branch-inclusive coverage 97.57%;
all measured modules exceed 95% statement coverage, Config Flow 99.20%.
PR #25 reported 33 full-package strict errors, down from 94 at v0.16.
Independent review of b469a94 reproduced zero errors across all 15 modules,
493 tests per HA version and the same coverage. HACS, Hassfest, Ruff, translation
parity and runtime dependency check passed (no additional runtime requirements).

The 54-rule matrix above remains evidence, not certification.
Current deltas and outstanding items:

| Rule | Candidate disposition |
| --- | --- |
| runtime-data | Evidence: typed shared entry and runtime coordinator (#23). |
| config-flow-test-coverage | Evidence: 100% statements and 99.68% branch-inclusive at #27. |
| test-coverage | Evidence: every measured module >95% statements in #27. |
| action-exceptions / exception-translations | Evidence: actions and lifecycle localization, #27 CI passed. |
| icon-translations | Evidence: state-specific diagnostic and refresh icons (#22); action icons added in #27; live rendering pending. |
| docs-data-update | Evidence: snapshot_missing reason and restart semantics documented (#21). |
| inject-websession | Evidence: HA transport and discovery sessions (#19); audit isolation/ownership. |
| strict-typing | Evidence: mandatory full-package mypy passes for 15 modules in #27. |
| appropriate-polling / log-when-unavailable | Partial: Retry-After and duplicate logs remain. |
| config-flow / docs-configuration-parameters | Partial: native menu and descriptions remain. |
| reauthentication-flow / reconfiguration-flow | Partial: incorrect-password UI check reported successful; multi-account recovery needs verification. |
| dynamic-devices / stale-devices | Intentional deviation: explicit member selection; bounded discovery cannot prove absence. |
| docs-supported-devices / docs-triggers | Partial: verify applicability and documentation. |

Unchanged rules retain their prior evidence or candidate N/A status; no blanket
upgrade to a tier. Stable task identity migration, persistent fingerprints,
SHA pinning, Markdown escaping, multi-entry naming and
dashboard privacy review remain backlog. Do not sacrifice export safety for a
Gold rule. The independent golden export is checked into tests/fixtures in #27, with integration-owned export and bus comparisons passing CI. See RELEASE_READINESS_0.17.0.md and CLAUDE_REVIEW_0.17.0.md.

## Final candidate evidence (PR #27)

[CI run 48748574659](https://github.com/fischmal/ha-spond-tracker/actions/runs/48748574659), head `8e0f88f8106b8830ea0033dcad72cddabe813b04`: all jobs passed. 497 tests per HA version, 1374/1392 statements (98.71%), 97.89% branch-inclusive coverage, Config Flow 250/250 statements (100%), 99.68% branch-inclusive, mandatory full-package mypy zero errors in 15 modules. Golden export regression passes. Live gates remain separate; no official quality tier claimed.

## Post-0.17 reliability checks

- Scheduled polling passes HTTP 429/503 Retry-After (seconds or HTTP date)
  to HA's UpdateFailed, preserving the longer normal interval and limiting
  the server hint to one day. Invalid hints use normal scheduling. HA applies
  the hint after setup. Manual actions and discovery are not retried.
- The coordinator delegates outage and recovery logs to HA. Per-account
  details are debug-only. Truncation warnings remain explicit.
- Discovery uses a cookie-free session borrowing HA's connector. Malformed
  member records fail discovery safely. Regression tests exercise recovery
  of the second account after a failed validation.
- Live multi-account checks remain separate. No tier claim or export change.
