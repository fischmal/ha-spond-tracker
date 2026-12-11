# v0.17.0 release candidate — Quality and architecture

## Sequence

1. Preserve v0.16.0 historical baseline: commit d968e379b904588c95e8897a43164b233247074e (PR #18). Its changelog already exists; use the v0.16.0 section for release notes, not the current main diff. Do not tag current main as v0.16.0. If dating the historical changelog, use a docs-only descendant on a separate release branch and verify its runtime tree is identical.
2. Publish the historical GitHub release only after maintainer acceptance of the outstanding live gates in RELEASE_READINESS_0.16.0.md. The tag is not yet verified as created. HACS should see the published release for the configured fork; verify manually.
3. Merge #26 only after required checks pass. Inspect the full strict-mypy diagnostics (currently advisory), resolve any remaining errors or explicitly document deferral. Freeze the exact candidate SHA for independent review.
4. Complete CLAUDE_REVIEW_0.17.0.md. Address critical/high findings and safety regressions before release; record decisions for remaining findings. Verify live HA 2026.12, entity IDs, all_events export, failure/recovery and dashboard.
5. Prepare a release-only commit on main: update integration manifest and .release-please-manifest.json to 0.17.0, date the existing changelog section with actual publication date, verify no duplicate section. Validate CI. Create v0.17.0 tag/release on that exact commit, verify HACS. Do not dispatch release-please blindly on already manually prepared changelog/version files.

## Evidence and gates

- [x] PR #25: 493 tests pass on each of HA 2026.3.1, 2026.9.1, 2026.10.4; 98.42% statements, 97.57% branch-inclusive coverage; HACS/Hassfest/Ruff/translation checks pass.
- [ ] #26 final CI and fresh full mypy results.
- [ ] Independent review on frozen SHA, documented disposition.
- [ ] Live compatibility and downstream failure/recovery; no destructive test on production calendar.
- [ ] Version manifests, changelog, release tag and HACS verification.
- [ ] Outstanding v0.16 live gates either satisfied or explicitly accepted by maintainer.

No official IQS tier claimed. User-selectable member devices and conservative absence semantics are intentional. Never infer cancellation from missing events.
