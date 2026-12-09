# Independent review handoff — v0.15.0

Review the complete repository at the final merged v0.15.0 candidate commit, not only the diff. This is a fork of agjendem/ha-spond-tracker; preserve upstream credit. Do not modify the repository or publish a release during review.

## Context and evidence

- Custom Home Assistant integration, installed through HACS; unofficial Spond API.
- Production remains v0.14.0; HA 2026.12.0. Minimum HA version in hacs.json is 2026.3.0.
- PR #7: 432 tests, 1085/1113 statements covered (97.5%); six CI checks passed. Latest candidate adds 95% regression floor and strict typing for two modules only. Recheck latest CI before relying on these additions.
- docs/QUALITY_REVIEW.md is a voluntary 54-rule inventory, not official certification. No Gold or Platinum claim.
- Downstream Google Sheets and Apps Script synchronization depends on stable entity IDs, Spond UIDs, all_events, all_events_count, last_updated, location_raw and technical RSVP values. Explicit declined/cancelled can cause calendar deletion; mere absence must never imply cancellation.

## Review priorities

1. Correctness and regressions: API failure, partial/truncated/malformed snapshots, conflict rejection across accounts and fetch windows, recovery, empty snapshots, event/task identity, timezone/DST, cancellation and repeated updates.
2. Architecture: coordinator lifecycle, SDK session ownership, polling and debounce, storage and recorder exclusions, repair issues, config flow, migration and unload. Check whether rejecting entire snapshots can create prolonged outages, and propose safer alternatives without silently choosing a destructive RSVP.
3. Privacy and security: logs, diagnostics, credentials, dependency and workflow risks, untrusted API fields. Review the actual SDK behavior where necessary.
4. Type safety: propose incremental TypedDict/data models and boundary validation while retaining the existing live attribute contract. Identify exact modules and avoid blanket ignores or casts used to hide errors.
5. Tests: identify meaningful missing scenarios and excessive mocking; distinguish statement coverage from branch/behavior coverage. Verify claimed results against CI or state that you could not run tests.
6. Quality Scale: independently assess each of the 54 rules against official current guidance, with evidence, applicability and remaining gaps. Custom integration requirements differ from Core.
7. UI/UX opportunities for v0.16.0: native HA configuration, readable freshness/availability, mobile calendar and task dashboard examples, localization and accessibility. Avoid unnecessary custom frontend dependencies. No changes to existing defaults or IDs without migration plan.

## Deliverables

Return a Markdown review with executive summary, prioritized findings (critical/high/medium/low), file and line evidence, impact, reproducible scenario, proposed fix, regression test, and confidence. Separate verified defects from hypotheses and optional enhancements. Include a rule-by-rule Quality Scale matrix and a consolidated implementation plan: release blockers for v0.15.0 versus v0.16.0 improvements. Identify limitations and any commands actually executed. Do not claim tests were run if they were not. Do not include real credentials, diagnostics or family data.

Do not rewrite the entire integration. The goal is a review that can be implemented in cohesive PRs after human assessment.
