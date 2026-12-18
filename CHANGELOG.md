# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## 0.18.0 (release candidate)

- Choose polling, tracked members or account management directly from the options menu. Existing settings and entity IDs are preserved.
- Add English, German and Norwegian field help. Keep account identifiers off the initial options screen.
- Respect Retry-After on scheduled polls, isolate discovery cookies, handle malformed rosters and consolidate outage logs.
- Test multi-account credential recovery and pin workflow actions. No changes to the calendar export or task response semantics.

## [0.17.0](https://github.com/fischmal/ha-spond-tracker/compare/v0.16.0...v0.17.0) (release candidate; publication date pending)

### Reliability
- Separate API lock wait and network operation timeouts; use HA-managed discovery sessions (#19).
- Mark disappearance from a successful bounded snapshot with `reason: snapshot_missing`; this is not a cancellation (#21).
- Reject task responses when the snapshot is unavailable or the selected task changes while waiting for the API lock (#21).

### UX and localization
- Localize action and coordinator lifecycle errors in English, German and Norwegian; omit unnecessary internal task identifiers (#22, #27).
- Use state-specific connection icons, central diagnostic icon definitions and icons for both actions.
- Clarify invalid credential and last-account removal feedback.

### Architecture and quality
- Add a typed configuration entry shared by the coordinator, platforms and diagnostics (#23).
- Type configuration flow results and normalized member, event and task records (#24–26).
- Test HA 2026.3.1, 2026.9.1 and 2026.10.4 in CI; report per-module and branch-inclusive coverage (#20).
- Add lifecycle, stale-task, snapshot-removal and localization regression checks.
- Full-package strict mypy is a mandatory CI check; PR #27 passed with zero errors across all 15 modules.
- PR #27 passed 497 tests per supported CI environment, 98.71% statement coverage, 97.89% branch-inclusive coverage and 100% Config Flow statement coverage.
- Add a checked-in synthetic golden export comparison, credential-dialog race tests and a task-write timeout regression test.

### Compatibility and limitations
- No intended changes to entity IDs, event UIDs, task keys or the `all_events` export schema.
- Three diagnostic/control entities no longer expose a static `icon` state attribute; icons are resolved from `icons.json`. Templates reading that attribute may need adjustment.
- Never delete external calendar events solely because they disappeared from a bounded snapshot.
- Restart comparison baselines are not persisted; changes during downtime are not replayed.
- No official Home Assistant quality tier is claimed.
- Document fork maintenance, AI-assisted development and upstream attribution in CONTRIBUTORS.md.

## [0.16.0](https://github.com/fischmal/ha-spond-tracker/compare/v0.15.0...v0.16.0) (in development)

### Added
- Optional native Lovelace examples for events, tasks, diagnostics and mobile layouts.
- Dedicated repair issue for event fetch limits, with actionable horizon guidance.
- Entry-wide refresh button, connection status and last successful poll timestamp; optional aggregate counters disabled by default.
- Masked password fields, account dropdowns and translated polling-setting descriptions.
- Remove inherited Norwegian HACS country restriction.
- Status-aware native HTTP client for Spond login and event reads.
- Reuse in-memory account tokens and HA-managed transport; one retry on read HTTP 401.

### Fixed
- Reject unsupported future configuration versions and malformed event response identifiers.
- Accept successful HTTP 2xx task responses without replaying writes.
- Remove member identifiers from migration and removal log messages.
- Treat token-less login responses, HTTP 429 and server failures as transient rather than invalid credentials.
- Never automatically replay task writes; detach entry sessions on unload or setup failure.
- Isolate connection repair issues and snooze storage per configuration entry.
- Scope task snoozes to each member and migrate legacy storage.
- Preserve tracked members and their entities when removing an account.
- Reject duplicate accounts across entries, ignoring case.
- Distinguish same-name tasks by ID when present in the same fetched event.
  Ambiguous legacy task keys must be updated; event UIDs remain unchanged.

### Dependencies and quality
- Remove the external Spond SDK; use HA-provided aiohttp.
- Expand strict typing to the HTTP client and error classifier, and restrict validation workflow permissions.

## [0.15.0](https://github.com/fischmal/ha-spond-tracker/compare/v0.14.0...v0.15.0) (2026-12-09)

### Added
- German translations for configuration, actions, sensor names, repair messages and calendar descriptions.
- Additional regression tests for translations, account management, setup and migration, action dispatch and Recorder history.
- CI audit of runtime Python requirements and their resolved dependencies.
- Minimum 95% overall statement coverage and incremental strict mypy checks.
- Typed normalized event, task and member records; additional account recovery and action lifecycle tests.

### Fixed
- Quarantine ambiguous member-name RSVP collisions rather than reject unrelated events; report a localized per-entry repair issue.
- Retry classified authentication failures before reauthentication, including failures of secondary accounts.
- Bound account polling, discovery and task responses to 60 seconds.
- Reject credential updates for accounts that are not configured.
- Preserve tracked members if discovery of any remaining account fails during account removal.
- Align English source strings with the shipped English translation.
- Correct outdated documentation of polling limits, availability and development requirements.
- Reject conflicting event responses across accounts and overlapping fetch windows instead of choosing an arbitrary RSVP.
- Skip malformed, timezone-less or reversed event/task timestamps in the HA calendar; handle invalid optional times safely.

### Privacy and storage
- Reduce personal information in configuration-flow logs.
- Exclude detailed task payloads from Recorder history, retaining live task attributes and numeric counts.

### Compatibility
- Existing event status codes, unique-ID generation and export attribute names are unchanged.
- External exporters must skip unavailable entities or missing export attributes rather than treating them as empty snapshots.
- Update blueprint descriptions and development/release documentation.

## [0.14.0](https://github.com/fischmal/ha-spond-tracker/compare/v0.13.2...v0.14.0)

### Fixed
- Retain the last complete snapshot when an account or event request fails, returns malformed data, or reaches the fetch limit.
- Detect the first new event after an empty calendar; ignore invalid GPS coordinate pairs.
- Recognize authentication failures explicitly and avoid exposing raw API response bodies in poll/task errors.

### Privacy and quality
- Diagnostics report aggregate counts instead of account and member details.
- Include the unreleased 0.13.3 quality foundation: HACS/Hassfest validation, coverage reporting, valid manifest and separate runtime calendar translations.
- Add regression tests for error handling, recovery, diagnostics, location data and the Home Assistant lifecycle.

### Compatibility
- Existing entity IDs, Spond UIDs and live export attribute names remain unchanged. No reconfiguration intended.
- Incomplete polls now mark the integration unavailable until a complete poll succeeds. Check freshness before exporting.

## 0.13.3 (included in 0.14.0)

- Add a voluntary 54-rule quality review and CI coverage reporting, HACS and Hassfest checks.
- Correct manifest metadata and translation schema; remove the unverified Gold declaration.

## [0.13.2](https://github.com/fischmal/ha-spond-tracker/compare/v0.13.1...v0.13.2)

- Exclude large event attributes from Recorder history while preserving live values and numeric states.

## [0.13.1](https://github.com/fischmal/ha-spond-tracker/releases/tag/v0.13.1)

- Expose all fetched events and original location metadata for external calendar synchronisation.

## [0.13.0](https://github.com/agjendem/ha-spond-tracker/compare/v0.12.2...v0.13.0) (2026-10-21)


### Features

* show meet-up and start time for events with a separate meet-up ([d49e118](https://github.com/agjendem/ha-spond-tracker/commit/d49e118ce980b6eff7e270bb8d93c02f1d49a522))


### Dependencies

* bump the pip-deps group with 2 updates ([143cf6c](https://github.com/agjendem/ha-spond-tracker/commit/143cf6c24674efca7a581c6fad0caf9f73a2d268))

## [0.12.2](https://github.com/agjendem/ha-spond-tracker/compare/v0.12.1...v0.12.2) (2026-09-10)


### Bug Fixes

* drop events a member is tied to only by a declined task ([0af36ef](https://github.com/agjendem/ha-spond-tracker/commit/0af36ef848c7520e66488dd837997e005559bcab))
* restore compatibility with Python below 3.14 ([9607065](https://github.com/agjendem/ha-spond-tracker/commit/96070656fc27807676c47ae003a19845de3f519a))


### Dependencies

* bump the pip-deps group with 2 updates ([f829b4d](https://github.com/agjendem/ha-spond-tracker/commit/f829b4db796fba6d465cc01b3086d0fea456f96b))
* bump the pip-deps group with 2 updates ([66eb52a](https://github.com/agjendem/ha-spond-tracker/commit/66eb52aa60abe014b05943b8d70ce8e193c73420))

## [0.12.1](https://github.com/agjendem/ha-spond-tracker/compare/v0.12.0...v0.12.1) (2026-08-29)


### Bug Fixes

* **blueprints:** make notifications actually send, and fire reminders before the task ([52686c5](https://github.com/agjendem/ha-spond-tracker/commit/52686c5b31cc3f320b1da0c7012693ec77f7a323))
* **calendar:** skip declined tasks in async_get_events ([2ee793b](https://github.com/agjendem/ha-spond-tracker/commit/2ee793bc775adaf747e055ba832ec652779d57ac))


### Dependencies

* bump the pip-deps group with 3 updates ([90137e0](https://github.com/agjendem/ha-spond-tracker/commit/90137e02e7ab0808965985b25083890715756be8))

## [0.12.0](https://github.com/agjendem/ha-spond-tracker/compare/v0.11.0...v0.12.0) (2026-08-23)


### Features

* allow a longer polling interval overnight ([340de88](https://github.com/agjendem/ha-spond-tracker/commit/340de8881709e2c276f191388d5f306d23cf2eca))
* optionally include events whose invitation has not been sent ([8025867](https://github.com/agjendem/ha-spond-tracker/commit/8025867819808a83e187bbf7a79b472432b5fbea))
* split the fetch so uninvited events use a shorter horizon ([ddd7d34](https://github.com/agjendem/ha-spond-tracker/commit/ddd7d34e3c0925bd9518e7135493a1519b2b6fac))


### Documentation

* state fetch sizes as gzipped bytes on the wire ([db6751a](https://github.com/agjendem/ha-spond-tracker/commit/db6751a2316b6e8d080273c7f1f0dee0a15d947d))

## [0.11.0](https://github.com/agjendem/ha-spond-tracker/compare/v0.10.0...v0.11.0) (2026-08-22)


### Features

* accept, decline and snooze Spond tasks from Home Assistant ([37b6d2c](https://github.com/agjendem/ha-spond-tracker/commit/37b6d2c676e676a90036fdd605aa96c8ccd46188))

## [0.10.0](https://github.com/agjendem/ha-spond-tracker/compare/v0.9.0...v0.10.0) (2026-08-22)


### Features

* manage tracked members from the options flow ([e64f329](https://github.com/agjendem/ha-spond-tracker/commit/e64f32928c7978c08563c5053571bb41de524b3f))


### Bug Fixes

* match tasks by member id and parse Spond's real task schema ([#45](https://github.com/agjendem/ha-spond-tracker/issues/45)) ([97a6620](https://github.com/agjendem/ha-spond-tracker/commit/97a6620c66f2915883a9f8c4807d5db39c3fb3b7))


### Dependencies

* bump the pip-deps group with 2 updates ([fefcb46](https://github.com/agjendem/ha-spond-tracker/commit/fefcb4626a719a5488a9cce6a853066a8d4297ea))

## [0.9.0](https://github.com/agjendem/ha-spond-tracker/compare/v0.8.2...v0.9.0) (2026-08-05)


### Features

* name devices "Spond - &lt;first name&gt;" ([a8c4b6e](https://github.com/agjendem/ha-spond-tracker/commit/a8c4b6edb321c58211f2301fd721f9611229427e))

## [0.8.2](https://github.com/agjendem/ha-spond-tracker/compare/v0.8.1...v0.8.2) (2026-08-05)


### Bug Fixes

* stop rendering the member name twice in entity names ([a85ca53](https://github.com/agjendem/ha-spond-tracker/commit/a85ca5344f0ff6be02b42303a412384aebe16feb))

## [0.8.1](https://github.com/agjendem/ha-spond-tracker/compare/v0.8.0...v0.8.1) (2026-08-05)


### Bug Fixes

* count multi-day events as happening on every day they span ([5ec1bfe](https://github.com/agjendem/ha-spond-tracker/commit/5ec1bfeada7284a3e84edfabfb2ede664d449b28))
* report the correct integration version in Home Assistant ([4c2dbc2](https://github.com/agjendem/ha-spond-tracker/commit/4c2dbc21cfc4cbeec2a3bda6fa9dc80c21d2f728))

## [0.8.0](https://github.com/agjendem/ha-spond-tracker/compare/v0.7.2...v0.8.0) (2026-08-05)


### ⚠ BREAKING CHANGES

* Home Assistant 2026.3.0 or newer is now required. Installs on HA 2026.1.x-2026.2.x run Python 3.13 and can no longer load this integration.

### Features

* require Home Assistant 2026.3.0 and target Python 3.14 ([9295417](https://github.com/agjendem/ha-spond-tracker/commit/9295417e7e6122c4d7e8d5e662ac4152e11b1aee))

## [0.7.2](https://github.com/agjendem/ha-spond-tracker/compare/v0.7.1...v0.7.2) (2026-08-05)


### Dependencies

* bump the pip-deps group across 1 directory with 3 updates ([70b1e0c](https://github.com/agjendem/ha-spond-tracker/commit/70b1e0c4863fc0cf6e73d7c746fa208060485e28))

## [0.7.1](https://github.com/agjendem/ha-spond-tracker/compare/v0.7.0...v0.7.1) (2026-06-05)


### Documentation

* switch license to GPL-3.0, add unofficial disclaimer ([1e4dc28](https://github.com/agjendem/ha-spond-tracker/commit/1e4dc289ef77e9e81d6ce303cc648c149109bdbc))
* translate README examples to English and fix prerequisites ([acc0201](https://github.com/agjendem/ha-spond-tracker/commit/acc0201491731881a05dc357946e06b68bff677d))
* use static MIT badge instead of dynamic GitHub license badge ([2334e77](https://github.com/agjendem/ha-spond-tracker/commit/2334e776ec2cb17c7194e6d1a959c589f3d1d72b))

## [0.7.0](https://github.com/agjendem/ha-spond-tracker/compare/v0.6.0...v0.7.0) (2026-06-04)


### Features

* bump quality_scale to gold in manifest ([a9288a7](https://github.com/agjendem/ha-spond-tracker/commit/a9288a72311cd918086ebea34f73bca4687ee118))

## [0.6.0](https://github.com/agjendem/ha-spond-tracker/compare/v0.5.0...v0.6.0) (2026-06-04)


### Features

* brand icons at correct sizes, icon-translations, quality_scale silver ([639e5f4](https://github.com/agjendem/ha-spond-tracker/commit/639e5f424855b1e2c6cee1aff49b9a4ea9f630eb))
* repair-issues Gold IQS rule — persistent connection failure notification ([33d5b0c](https://github.com/agjendem/ha-spond-tracker/commit/33d5b0c2e1fb756cb98f93876fb40d75ed10ed07))


### Documentation

* add CLAUDE.md with full IQS checklist and project context ([f8b96f7](https://github.com/agjendem/ha-spond-tracker/commit/f8b96f7c055e63c50b90e58297ebe1a8feab0396))
* add use-cases section (Gold IQS docs-use-cases) ([2d25cda](https://github.com/agjendem/ha-spond-tracker/commit/2d25cda159bc1575a4891bc535c108321775c67c))
* mark Gold IQS complete in CLAUDE.md ([14505df](https://github.com/agjendem/ha-spond-tracker/commit/14505dfae7e33b74463654bf5d85045f132a9ad8))

## [0.5.0](https://github.com/agjendem/ha-spond-tracker/compare/v0.4.0...v0.5.0) (2026-06-04)


### Features

* add config flow tests; fix OptionsFlow config_entry compat ([48b7f25](https://github.com/agjendem/ha-spond-tracker/commit/48b7f251f60301b98e6caf3f0b8927f4254b209d))
* add DeviceInfo to group entities per tracked member ([e780b63](https://github.com/agjendem/ha-spond-tracker/commit/e780b63e0882451d1df0cf0e63241ca0a9a65b01))
* add diagnostics platform and reconfiguration flow ([063a20c](https://github.com/agjendem/ha-spond-tracker/commit/063a20c3dd5684a5c934f8b313859e3e04352fd4))
* add native Home Assistant integration (custom_components) ([d926a59](https://github.com/agjendem/ha-spond-tracker/commit/d926a59976975db6c565a0cdfd15c79625f05b12))
* add reauthentication flow (Silver IQS) ([bf9d52f](https://github.com/agjendem/ha-spond-tracker/commit/bf9d52f097b57aa5eb5e6f832841e0bdf5cc9ac5))
* entity-translations, log-when-unavailable, and expanded test coverage ([fe08fef](https://github.com/agjendem/ha-spond-tracker/commit/fe08fef256f1dceeac3a78ba89cae8d7184f3c30))
* replace AppDaemon app with native HA integration ([f9714e7](https://github.com/agjendem/ha-spond-tracker/commit/f9714e77ce7392094b78528ae82a83fc0d586e4f))


### Bug Fixes

* add issue_tracker to manifest and local brand icon ([f233c86](https://github.com/agjendem/ha-spond-tracker/commit/f233c8688c43fa1c60c23f77d5c4469456a1a162))
* load translations async via executor, cache on coordinator ([dfe0d3d](https://github.com/agjendem/ha-spond-tracker/commit/dfe0d3d16e12a2bf2fe2caa611c39ad668803e71))
* resolve all ruff lint errors (unused imports, RUF012, RUF059) ([29d1202](https://github.com/agjendem/ha-spond-tracker/commit/29d12023e7ca32cf329fc1584525b58722c746d9))


### Documentation

* add recorder.exclude guidance for sensor attributes ([bbf9c01](https://github.com/agjendem/ha-spond-tracker/commit/bbf9c01a1a568c2227417e1e89fbc3517c260793))


### Refactoring

* remove AppDaemon-era ICS helpers and v1 legacy fallback ([b28df99](https://github.com/agjendem/ha-spond-tracker/commit/b28df9933715e60085eaa39296b453624ba79ce6))
* use entry.runtime_data, PARALLEL_UPDATES; add removal docs ([232bccf](https://github.com/agjendem/ha-spond-tracker/commit/232bccfb3be790d715491261fa7df3d2cd95a710))

## [0.4.0](https://github.com/agjendem/ha-spond-tracker/compare/v0.3.0...v0.4.0) (2026-06-01)


### Features

* ship 4 automation blueprints for Spond events ([d9ac884](https://github.com/agjendem/ha-spond-tracker/commit/d9ac884b53ee00da47227213ef58e1893ceeb628))

## [0.3.0](https://github.com/agjendem/ha-spond-tracker/compare/v0.2.1...v0.3.0) (2026-05-31)


### Features

* configurable poll schedule via cron + colored status emoji ([7c1238f](https://github.com/agjendem/ha-spond-tracker/commit/7c1238f582b01a4e1f8b3e9418c8d4f55fc32c11))

## [0.2.1](https://github.com/agjendem/ha-spond-tracker/compare/v0.2.0...v0.2.1) (2026-05-30)


### Documentation

* add status badges to README ([1348c2f](https://github.com/agjendem/ha-spond-tracker/commit/1348c2fdde5e563c0043145df5c916ed3d9d073f))


### Refactoring

* split spond_tracker.py into helpers + i18n modules ([edba01a](https://github.com/agjendem/ha-spond-tracker/commit/edba01a74bf1a19204c0337657a57e3070c9c853))

## [0.2.0](https://github.com/agjendem/ha-spond-tracker/compare/v0.1.0...v0.2.0) (2026-05-30)


### Features

* make timezone configurable via apps.yaml ([639b676](https://github.com/agjendem/ha-spond-tracker/commit/639b676c408b1fd53201dbacede8620ab627bdca))

## [Unreleased]

## [0.1.0] - 2026-05-30

Initial public release.

### Added

- AppDaemon app `SpondTracker` that polls Spond on a fixed schedule
  (hourly 06–14, every 30 min 15–22:30, idle 23–06) and syncs events +
  tasks into Home Assistant.
- Per-tracked-member local calendar `.ics` output, written into a
  caller-supplied `local_calendar` config entry. Past events are
  preserved across polls; future events are replaced wholesale.
- Multi-account aggregation: log in with one or more Spond accounts and
  the app de-duplicates events per tracked member.
- Status-aware calendar output: emoji prefix in SUMMARY for accepted /
  declined / unanswered / waitinglist / cancelled events. Cancelled
  events show a localized `CANCELLED:` / `AVLYST:` prefix. Declined
  events are excluded from the calendar entirely.
- Task tracking: tasks assigned to a tracked member are written as
  dedicated VEVENTs (with a `📋` prefix) and aggregated into
  `sensor.spond_<canonical>_tasks` with full structured attributes.
- HA event-bus integration: `spond_event_added`, `spond_event_removed`,
  `spond_event_changed`, `spond_event_cancelled`, `spond_task_assigned`
  fire on poll-over-poll diffs, usable as automation triggers.
- Localization: user-facing text loaded from
  `apps/spond_tracker/translations/{en,nb}.json` with fallback chain
  `lang → language-base → en`. Set `language: en` (default) or
  `language: nb` in `apps.yaml`. The legacy code `no` is accepted as a
  deprecated alias for `nb`.
- HACS metadata: `hacs.json`, `info.md` for the install modal,
  `appdaemon` GitHub topic.
- CI: `validate.yml` runs `hacs/action` on push and PR; `lint.yml` runs
  `ruff` and JSON-validates each translation file.
- Runtime dep pin: `spond==1.2.1` documented in `requirements.txt`.
- Dev dep pin: `ruff==0.15.15` in `requirements-dev.txt`, matched by CI.

[Unreleased]: https://github.com/agjendem/ha-spond-tracker/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/agjendem/ha-spond-tracker/releases/tag/v0.1.0
