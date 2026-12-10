# v0.16.0 release readiness — 2026-12-10

## Verified baseline

Main after PR #16: `771c2f4bb3227a1c889567570e14eb41aa841f45`.
[CI](https://github.com/fischmal/ha-spond-tracker/actions/runs/48562949411):
all seven checks passed, 484 tests passed, 1335/1368 statements covered
(97.59%). Python 3.14.10; HA 2026.9.1 via fixture 0.13.364.
Integration initialization coverage is 88.04%; all other measured modules
are above 95%. Config flow is 98.80%, not 100%. PR #17 adds a removal
regression test; its results are not yet measured. Strict mypy covers four
modules only. Additional runtime requirements are empty; dependency audit
job passes by skipping the empty list, not by auditing all HA dependencies.
HACS and Hassfest passed. No official quality tier is claimed.

Both version manifests are 0.16.0; HACS minimum remains HA 2026.3.0.
Latest published release is v0.15.0; v0.16.0 tag was not found.
Release-please is manual-dispatch and configured to update the integration
manifest. Do not blindly dispatch it: verify the resulting version and
target commit, because the candidate version was already advanced.

## Review disposition

| Scope | Disposition |
| --- | --- |
| R-01, R-02, R-05, R-13, R-14 | Collision quarantine, entry isolation, explicit removal and scoped snoozes implemented; structural member identity remains a migration project |
| R-06 | Same-name task disambiguation within a snapshot implemented; identity across changing duplicate sets remains open |
| R-03/R-04, R-08, R-09, R-15, R-19 | Native HTTP boundary, bounded auth recovery, timeouts and owned transport implemented; real token longevity and writes need validation |
| R-07/R-16 | Export safety contract and synthetic lifecycle tests exist; independent live downstream failure/recovery verification remains open |
| R-10–R-12, R-17–R-21, T1–T5 | Partial improvements in validation, typing, privacy and tests; re-evaluate individually in independent review, not blanket closure |
| UX01–UX03, UX05, UX07 | Refresh, diagnostics, fetch-limit repair, dashboard examples and HACS metadata implemented |
| UX04, UX06 | Improved field descriptions and selectors; native options menu and translated action exceptions deferred |
| Persistent fingerprints | Deferred; review restart semantics and storage/privacy before implementation |
| HA version matrix | Open; verify matching fixture pins for minimum and current HA before adding jobs |
| Separate frontend | Optional follow-up repository, not a release dependency |

## Release gates

- [x] Verify previous main CI, manifest alignment and HACS metadata.
- [ ] Verify PR #17 and final merged main CI, record new test/coverage results.
- [ ] Independent Claude review of exact merged commit; resolve confirmed critical/high release blockers.
- [ ] Install exact candidate on HA 2026.12; confirm stable entity IDs,
  event UID, export schema, freshness, status, manual refresh and logs.
- [ ] Validate external calendar synchronization with an isolated failure
  and recovery test. Never manufacture a production cancellation.
- [ ] Verify native cards in actual HA, mobile and desktop.
- [ ] Confirm advertised minimum HA compatibility or explicitly revise support.
- [ ] Confirm version/tag/target and maintainer approval before publishing.

The maintainer reports no errors after PR #15. This is useful smoke evidence,
not a complete live write, version matrix or long-duration reliability test.
Do not infer cancellation from missing events or failed snapshots.
See [previous export and rollback checklist](RELEASE_READINESS_0.15.0.md).

## Draft release notes

v0.16.0 — Native API, reliability and observability.
Entry-scoped diagnostics, manual refresh, improved account/member handling,
native HTTP client without additional runtime SDK, fetch-limit repairs,
privacy and validation improvements, and optional native Lovelace examples.
Existing export contract preserved by design; ambiguous legacy task keys may
need updating. No measured performance improvement or official quality tier
claimed. Publish only after the release gates are satisfied.
