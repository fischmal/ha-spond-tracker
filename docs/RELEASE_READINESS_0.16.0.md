# v0.16.0 release readiness — 2026-12-10

## Verified baseline

Main after PR #16: `771c2f4bb3227a1c889567570e14eb41aa841f45`.
[CI](https://github.com/fischmal/ha-spond-tracker/actions/runs/48562949411):
all seven checks passed, 484 tests passed, 1335/1368 statements covered
(97.59%). Python 3.14.10; HA 2026.9.1 via fixture 0.13.364.
Integration initialization coverage is 88.04%; all other measured modules
are above 95%. Config flow is 98.80%, not 100%. PR #17 adds a removal regression test; independent results follow below. Strict mypy covers four
modules only. Additional runtime requirements are empty; dependency audit
job passes by skipping the empty list, not by auditing all HA dependencies.
HACS and Hassfest passed. No official quality tier is claimed.

Both version manifests are 0.16.0; HACS minimum remains HA 2026.3.0.
Latest published release is v0.15.0; v0.16.0 tag was not found.
Release-please is manual-dispatch and configured to update the integration
manifest. For v0.16.0 use the manual publication procedure below; do not
dispatch release-please for this candidate.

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
- [x] Independent Claude review of `03c9e12`; no critical/high findings. Conditional GO; remaining gates below.
- [ ] Install exact candidate on HA 2026.12; confirm stable entity IDs,
  event UID, export schema, freshness, status, manual refresh and logs.
- [ ] Validate external calendar synchronization with an isolated failure
  and recovery test. Never manufacture a production cancellation.
- [ ] Verify native cards in actual HA, mobile and desktop.
- [x] Independent tests pass on HA 2026.3.1 (minimum series), 2026.9.1 and 2026.10.4.
- [ ] Check incorrect-password login behavior once; if HTTP 400/422 is confirmed as invalid credentials, fix classification specifically at the login boundary and retest.
- [ ] Observe token reuse for at least 24 hours; verify a single read retry on expiry when observable.
- [ ] Verify a real task response using a harmless test task, if available; otherwise explicitly record the unverified live-write gate.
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

## Independent review evidence

Claude reviewed main at `03c9e126a71fffcfa7efb8d453cb7315c5ea8971` on 2026-12-10. Reported results: 485 regular tests and 10 synthetic reproduction tests pass on all three HA versions above; 98.03% statements, 97.15% branches (HA 2026.9.1). Initialization coverage 94.57%; strict mypy passes within its four-module scope only. HA 2026.12 fixture unavailable to reviewer. No live accounts or rendering were tested. The push workflow lookup for this commit returned successful Validate and Lint workflows; this does not establish all final PR checks.

## Manual publication procedure (N-01)

Both version manifests already contain 0.16.0; release-please could propose 0.17.0 because its manifest represents the previous release. Do not run that workflow for v0.16.0. After all gates and maintainer approval:

1. Verify the final candidate and CI, and ensure the tag/release does not already exist. Check both manifests contain 0.16.0.
2. Replace the single 0.16.0 changelog heading's `in development` with the actual publication date in a final reviewed commit; validate it. Do not add a duplicate changelog section.
3. Create tag `v0.16.0` and a GitHub release on that exact approved commit in the fork. Verify HACS sees 0.16.0, not 0.17.0.
4. Keep the release-please manifest at 0.16.0 for the next cycle; verify the next generated release PR before merging. Never publish upstream from this procedure.

## Follow-up backlog

- Client/lifecycle: N-02, N-09, N-11; observe N-04.
- Tests/CI: N-07, R-15/R-16/R-18; add regression tests and export golden schema.
- Identity/events: R-06/R-10/R-12; preserve legacy compatibility and assess privacy before storing fingerprints.
- UX/privacy: N-05/N-06/N-10/N-11, R-20/R-21; validate native cards.
- Typing: expand strict scope incrementally. Measure large attributes before redesign (R-11).

Independent reproductions asserting open behavior must be converted to desired-behavior regression tests when fixing the corresponding findings, not treated as proof the issue is resolved.
