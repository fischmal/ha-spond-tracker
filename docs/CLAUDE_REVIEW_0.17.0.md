# Independent Claude review brief — v0.17.0

Review the exact merged candidate SHA in fischmal/ha-spond-tracker, not upstream, not an earlier checkout. Record SHA and date. Compare reviewed v0.16 baseline 03c9e126a71fffcfa7efb8d453cb7315c5ea8971 and PRs #18–26. Read QUALITY_REVIEW.md, both RELEASE_READINESS files, CHANGELOG.md, README, tests and workflows. This is a review, not permission to modify or publish the repository. Use synthetic data, never real account credentials or calendar writes.

## Reproduce

- Python 3.14; install requirements-dev.txt. Run ruff check ., ruff format --check ., pytest --cov=custom_components.spond_tracker --cov-report=term-missing --cov-fail-under=95, then pytest --cov=custom_components.spond_tracker --cov-branch --cov-report=term-missing --cov-fail-under=0.
- Run mypy and mypy --strict custom_components/spond_tracker independently; do not mistake the advisory full-package step for a zero-error result.
- Reproduce CI matrix using matching fixtures as defined in lint.yml; try HA 2026.12 if compatible fixture exists; report unavailable environments honestly.
- Inspect HACS/Hassfest, translation key and placeholder parity, state-specific icon validity, and action exception behavior. Verify release manifests and changelog/tag targets separately from runtime correctness.

## Prioritized review

1. Data safety: partial/malformed/truncated/conflicting snapshots, event absence versus explicit cancellation, reload/restart baseline, downstream all_events contract, stable UIDs, same-name collisions, task-only events, stale task writes and lock timing. Verify no destructive inference from absence; include golden export comparison.
2. Transport: entry-owned versus shared sessions, cookie isolation, shutdown/cancellation, token reuse and one read retry, no write replay, HTTP 400/401/403/422/429, Retry-After, timeout budgets and logging. Distinguish observed failures from hypotheses.
3. Config flow: duplicate accounts, reauth/reconfigure helpers, removed-account race, preservation of tracked members, config migration, complete coverage including unexpected exceptions.
4. Typing: validate actual full strict result; review casts, Any at JSON/HA boundaries, typed storage, date narrowing, options result types, import compatibility, no blanket ignores.
5. UX/privacy: EN/DE/NB, action error redaction, diagnostic icons, native dashboards desktop/mobile (Firefox), Markdown escaping, third-party names and multi-entry device naming. Do not claim rendering tested if only static review.
6. IQS: all 54 rules, current evidence and applicability. Bronze/Silver goals; Gold rules may be intentionally deferred for this custom integration (manual tracked-member selection, bounded discovery). Do not alter safety semantics to achieve a tier.
7. Release: v0.16 historical baseline versus v0.17 candidate, changelog accuracy, compatibility, remaining live gates, rollback and HACS update.

## Deliverables

- Markdown report: executive summary, GO / CONDITIONAL GO / NO GO, exact SHA, environment, commands, actual results and coverage per module.
- Findings table: ID, severity, file/line, reproducible evidence, risk, recommendation, prior finding disposition (fixed/partial/open/not applicable).
- Separate synthetic regression tests for actionable findings; distinguish tests proving current behavior from desired behavior. Do not weaken existing tests.
- Prioritized release blockers versus deferred backlog; specific live checks not reproducible in review.
- Complete IQS matrix with evidence and intentional deviations, not official certification.

Prior measured baseline (#25): 493 tests per three HA versions, 98.42% statement coverage, 97.57% branch-inclusive, Config Flow 99.20%, 33 full-package strict errors (94 in prior independent review). Re-measure rather than assume #26 fixes all findings.
