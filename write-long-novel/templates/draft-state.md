# Provisional draft state

- Composition-mode authority: `provisional-manuscript`
- Canon base and canonical waterline: `C###`
- Current draft range: `C###-C###` | leave empty only when there is no current draft
- Last reviewed draft snapshot SHA-256: `<lowercase-64-sha256>` | leave empty only when there is no current draft
- Superseded-snapshot history location: `drafts/history`

## Current draft index

| Draft | Version and text hash | Writer-input snapshot SHA-256 | Working approval | Reviews tied to both hashes | Unresolved proposals |
|---|---|---|---|---|---|

## Provisional continuity

- Facts later drafts currently depend on:
- Timeline, locations, knowledge, objects, and resources:
- Open consequences, promises, and relationships:
- Contradictions or `UNKNOWN` items:
- Evidence: use `D-C###@<short-hash>` only

## Promotion state

- Candidate freeze range and exact hashes: `C###-C### | C###=<sha256>; ...` | leave empty until a freeze is being prepared
- Approved source-to-canon target mapping and proposed transaction-inventory digest:
- Boundary review required: `continuity=<reviews/continuity-scale-report-path>@<lowercase-64-report-sha256> | narrative=<reviews/narrative-scale-report-path>@<lowercase-64-report-sha256>` | leave empty until a freeze is being prepared
- Canon approval state, exact source-draft hashes, mapping, inventory digest, scope, and date:
- Last completed checkpoint or promotion: <ID, date, and digest> | `NONE—no completed checkpoint or promotion`
- Promotion blockers: `NONE—checked the frozen range and no promotion blocker remains` | name every blocker until a freeze is ready

The optional working-review cadence and `--working-checkpoint` eligibility are defined only in `references/project-schema.md`. A qualifying unfinished-unit row may use `WORKING_APPROVED` with `continuity=PASS; narrative=DEFERRED; line-and-voice=DEFERRED`, and `reader-pull=DEFERRED` when cold review is active. Deferred reports are not written as pretend passes. The row still binds exact current prose and Writer-input hashes; the snapshot attests this factual checkpoint only. Completed units, ordinary validation, freeze, and canon require the full current applicable review set.

This file enables continued drafting; it is not canon. Each of the five control fields above occurs exactly once: authority is exactly `provisional-manuscript`, canon base is exactly the current `C###` waterline, and the history location is exactly `drafts/history`; do not add commentary to those values. Keep the table directly under `Current draft index`, in ascending chapter order. Leave only its header and separator when there are no drafts; add real six-cell `C001`-style rows, never the `C###` documentation placeholder. During ordinary work, the proposal column may hold substantive proposal IDs and promotion blockers may remain open. A freeze must start at the first current draft row. To prepare it, every in-range proposal cell must use exactly `NONE—no unresolved proposal remains`, `Promotion blockers` must use exactly `NONE—checked the frozen range and no promotion blocker remains`, and the boundary field must bind both current scale reports in the exact continuity-then-narrative order above. The two reports always use the same identity, scale, and report range. For `arc`, `volume`, or `explicit-range`, that report range equals this candidate freeze range. For `full-manuscript`, this field still freezes the current-draft prefix being promoted, but both `BOOK`/`WHOLE-BOOK` reports cover the complete working manuscript from its first canonical chapter through its last current draft. Neither report may live under `reviews/history/` or bind this draft-state file as a supporting source. Freeze and validate the provisional snapshot, obtain canon approval for the exact source hashes, target mapping, and proposed transaction-inventory digest, then mechanically construct and fully validate the canonical after-set before committing it through the locked journal transaction. Do not copy provisional claims into canonical ledgers earlier. The active transaction phase belongs only to `staging/transactions/<id>/journal.json`; this draft-state file records completed checkpoints or promotions, never `PREPARED` or `COMMITTING`. In the same promotion, retire every promoted file from the current draft index and `manifest/draft-hashes.sha256`; preserve it under `drafts/history/` only when it meets the qualified-history rule. Any remaining current drafts begin at the new canonical waterline plus one.
