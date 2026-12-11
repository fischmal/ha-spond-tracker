# v0.17.0 release candidate — Quality and architecture

## Sequence

1. Preserve v0.16.0 historical baseline: commit d968e379b904588c95e8897a43164b233247074e (PR #18). Its changelog already exists; use the v0.16.0 section for release notes, not the current main diff. Do not tag current main as v0.16.0. If dating the historical changelog, use a docs-only descendant on a separate release branch and verify its runtime tree is identical.
2. Publish the historical GitHub release only after maintainer acceptance of the outstanding live gates in RELEASE_READINESS_0.16.0.md. The tag is not yet verified as created. HACS should see the published release for the configured fork; verify manually.
3. #26 merged and independently reviewed at b469a94. #27 makes full strict mypy mandatory, adds golden export and remaining targeted tests, localizes lifecycle errors and updates icons/documentation. Verify CI before release.
4. Independent review completed (CONDITIONAL GO, no critical/high findings). Address release ordering and record #27 CI results; defer cookie isolation, Retry-After, malformed member handling, identity migration and duplicate logs to later targeted work. Verify live HA 2026.12, entity IDs, all_events export, failure/recovery and dashboard.
5. Prepare a release-only commit on main: update integration manifest and .release-please-manifest.json to 0.17.0, retain the existing changelog section and date it on the actual publication day, verify no duplicate section. Validate CI. Create v0.17.0 tag/release on that exact commit, verify HACS. Do not dispatch release-please blindly on already manually prepared changelog/version files.

## Evidence and gates

- [x] PR #25: 493 tests pass on each of HA 2026.3.1, 2026.9.1, 2026.10.4; 98.42% statements, 97.57% branch-inclusive coverage; HACS/Hassfest/Ruff/translation checks pass.
- [x] #26 final main CI passed; independent review of b469a9460cbf71e942ff825ee643678c7dc338f7 reproduced 493 tests, 98.42% statements and zero full strict errors.
- [x] Independent Claude review: CONDITIONAL GO, no critical/high findings; release ordering and live gates remain.
- [x] #27 CI including mandatory full-package mypy and golden comparison: [run 48748574659](https://github.com/fischmal/ha-spond-tracker/actions/runs/48748574659), 497 tests per HA version, 98.71% statements, 97.89% branch-inclusive, 100% Config Flow statements and zero mypy errors.
- [ ] Live compatibility and downstream failure/recovery; no destructive test on production calendar.
- [ ] #28 release candidate CI, actual publication date, tag and HACS verification. Both version manifests updated in #28; do not publish before the maintainer accepts the live gates.
- [ ] Outstanding v0.16 live gates either satisfied or explicitly accepted by maintainer.

No official IQS tier claimed. User-selectable member devices and conservative absence semantics are intentional. Never infer cancellation from missing events.

## Publication order and status

The GitHub API lookup on 2026-12-11 found neither v0.16.0 nor v0.17.0 as a resolvable tag. Publish v0.16.0 on historical commit d968e379b904588c95e8897a43164b233247074e first (or explicitly mark it not latest if publishing later). Use its existing changelog as the release notes. Do not tag the new main as v0.16.0. The v0.17.0 tag must point to the approved, CI-verified release commit. Changelog publication dates are pending until known, not assumed from the merge date. Do not run release-please for these manually prepared releases. No release or live verification is implied by the merge of #28.
