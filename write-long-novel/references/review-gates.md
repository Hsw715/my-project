# Continuity and authority review gates

Keep this review factual. Use `narrative-review-gates.md` for character performance, narrator ethics, theme, pacing, scene value, social pressure, and prose quality.

## Verdicts

- `PASS`: no blocker or major factual issue remains at the requested scale.
- `REVISE`: the authoritative answer is known and a bounded correction can restore continuity.
- `BLOCKED`: required sources are missing, unreadable, stale, hash-mismatched, beyond the verified waterline, or too contradictory to audit safely.
- `AUTHOR_DECISION_REQUIRED`: equal or unresolved authority sources support materially different canon, direction, or effective ranges and the hierarchy cannot resolve them. Present the exact conflict and bounded choices; do not choose or invent a reconciliation.

Do not use `AUTHOR_DECISION_REQUIRED` for an ordinary error with a clear higher-authority source. Do not use `RECALIBRATE` for aesthetic disagreement in this factual review; route that issue to the narrative reviewer.

In `provisional-manuscript` mode, treat the exact files and hashes named by `drafts/00-draft-state.md` and `manifest/draft-hashes.sha256` as valid working evidence only inside the authorized unlocked range. The canonical waterline still governs `chapters/`; it does not by itself invalidate a correctly identified draft. Return `BLOCKED` for a missing or mismatched draft snapshot, and never let provisional evidence alter locked canon during review.

For `serial-canon`, a reviewable candidate exists only at the live project's fixed `staging/current-candidate/` descendant and only for its exact `--candidate-scope`. Return `BLOCKED` when it is detached, its recorded live waterline or manifest is stale, any locked prose outside scope differs from live bytes, a preapproval candidate has already advanced approval or adopted-chapter state, or a promotion-ready candidate lacks exact approval coverage. Candidate prose inside scope remains unapproved evidence until transactional promotion.

## Evidence contract

Every required dimension, including a pass, must use:

`Conclusion — exact evidence — continuity or authority impact — minimum required correction`

- Record the exact source paths and SHA-256 values read.
- For every current-workflow, recorded-adopted, or candidate pending-adoption chapter report, bind both the exact text hash and the required execution brief's exact Writer-input snapshot hash; either change invalidates the report.
- Cite chapters, rules, decisions, ledger entries, or manifest lines precisely.
- Explain what the evidence proves and note material counterevidence.
- For a supported pass, write a checked-none correction naming the evidence checked, such as `None—checked the bound evidence and no correction is required`; a bare `None` is invalid.
- Recommend only the smallest factual correction. Do not rewrite prose, choose an aesthetic direction, or silently update canon.

## Continuity violations and routing

The violations below do not all imply a `BLOCKED` verdict. Route a source-resolvable error to `REVISE`; use `BLOCKED` only when required evidence is unavailable or unsafe to use; use `AUTHOR_DECISION_REQUIRED` only when valid authority sources remain incompatible after applying the hierarchy.

- Contradict approved chapter text or an effective user correction.
- Use a missing, unread, stale, ambiguous, or model-invented source as canon.
- Break identity, relationship status, death or alive state, location, chronology, or knowledge boundary.
- Change an approved plot direction, ending, major reveal, relationship, time jump, or project rule without the required authority.
- Resolve, abandon, or materially alter a major foreshadowing or factual obligation incorrectly.
- Produce the wrong chapter, omit an approved required outcome, or violate a hard platform or content restriction.
- Rely on locked prose whose hash does not match the canonical manifest or lies beyond the verified waterline, or on provisional prose not present in the authorized current draft snapshot.
- Encounter different texts with the same chapter number or an unresolved gap in the required source range.

Return `BLOCKED` when the evidence needed to determine correctness is unavailable. Return `AUTHOR_DECISION_REQUIRED` when the evidence exists but authority cannot select among incompatible valid sources.

## Major factual issues

- Fail to reconcile quantity, price, inventory, money, travel time, injury, object, document, capacity, ownership, access, or physical layout.
- Miss a promise, threat, deadline, order, debt, injury, held object, active restriction, or closing state that must carry forward.
- Give a character information they have not learned, or conceal information they already acted on without an evidenced explanation.
- Reset a factual consequence or resource between chapters without the event, time, condition, or cost required for recovery.
- Introduce a major premise without marking it as a proposal.
- Cite the wrong source or leave a material factual claim unsupported.
- Let summaries, ledgers, or current-state files override contradictory approved prose instead of marking them stale.

## Minor factual issues

- Local naming, formatting, source-label, or factual phrasing imprecision that does not change story meaning or authority.

## Scale-specific gates

### Chapter

Verify:

- opening state and relevant carryover through a continuity carrier authorized by the constitution; require direct causal carryover from the immediately prior chapter only when that route is active;
- time, location, travel feasibility, access, and simultaneous events;
- identity, relationship status, injuries, ability, and physical condition;
- knowledge gained, concealed, shared, inferred, and acted upon;
- money, quantities, objects, documents, ownership, capacity, and resource use;
- active promises, threats, deadlines, open consequences, and closing state;
- approved outcome, forbidden deviations, foreshadowing, and proposal marking.

### Structural unit

In addition to chapter checks, reconcile across the complete arc:

- elapsed time, travel, work capacity, recovery, and resource depletion;
- how information moves between people and when each person can act on it;
- deadlines, debts, orders, injuries, promises, restrictions, and factual consequences carried across chapter boundaries;
- changes in relationship status, access, ownership, held evidence, and location;
- every introduction, development, deferral, and resolution of active foreshadowing.

Do not let a correct final arc state hide an impossible intermediate transition.

### Long arc or volume

Additionally verify:

- the cumulative timeline, season, age, travel, healing, supply, finance, and capacity model;
- identity, family, institutional, occupational, legal, and relationship changes with their effective chapters;
- long-lived objects, documents, secrets, injuries, obligations, and access permissions;
- foreshadowing status, earliest and latest payoff boundaries, and abandoned items authorized by the user;
- consistency among approved prose, canon, timeline, ledgers, current state, hashes, waterline, and replacement history.

### Whole book

Additionally verify:

- complete chapter numbering, unique chapter identity, source coverage, hashes, and archive waterline;
- no unresolved duplicate, missing required chapter, corrupt source, or unrecorded replacement;
- master-outline outcomes, user corrections, fixed reveals, ending state, and their effective ranges;
- global identity, chronology, location, knowledge, relationship, object, money, and foreshadowing consistency;
- every intentional unresolved factual question is distinguished from an accidental missing answer.

## Required chapter report

```markdown
# C### continuity review
Verdict: PASS | REVISE | BLOCKED | AUTHOR_DECISION_REQUIRED
Text SHA-256: <full hash of the exact chapter reviewed>
Writer-input snapshot SHA-256: <full hash from the required execution brief>

## Sources and hashes
- Source bindings: `<project-relative-path>@<lowercase-64-sha256>; ...`

## Opening state, time, and location
- Conclusion:
- Exact evidence:
- Impact:
- Minimum correction:

## Identity, relationships, and physical state
- Conclusion:
- Exact evidence:
- Impact:
- Minimum correction:

## Character knowledge
- Conclusion:
- Exact evidence:
- Impact:
- Minimum correction:

## Quantities, money, documents, objects, and access
- Conclusion:
- Exact evidence:
- Impact:
- Minimum correction:

## Consequences, promises, threats, and deadlines
- Conclusion:
- Exact evidence:
- Impact:
- Minimum correction:

## Foreshadowing, approved direction, and closing state
- Conclusion:
- Exact evidence:
- Impact:
- Minimum correction:

## Blockers, authority conflicts, and proposals
- None—checked against the bound sources and no blocker remains
```

Do not omit a required section. The source bindings must include the exact current reviewed prose path exactly once, with its live hash, except that an already promoted report may retain the sole byte-identical retired-draft surrogate defined in `references/project-schema.md`. A bare `None` is not evidence: when no correction or blocker remains, record a checked-none statement naming what was checked. When a blocker exists, replace that whole checked-none line with `- Conclusion — exact evidence — impact — minimum correction: <four substantive parts separated by em dashes>`.

## Required scale report

```markdown
# [A### | V### | BOOK] continuity audit
Scale: STRUCTURAL_UNIT | LONG-ARC_OR_VOLUME | WHOLE-BOOK
Range: C###-C###
Verdict: PASS | REVISE | BLOCKED | AUTHOR_DECISION_REQUIRED

## Sources, hashes, and verified range
- Verified range and chapter hashes: `C###-C### | C###=<sha256>; ...`
- Supporting source bindings, when needed: `<project-relative-path>@<lowercase-64-sha256>; ...`

## Required dimensions
- [dimension]
  - Conclusion:
  - Exact chapter and project-file evidence:
  - Impact at this scale:
  - Minimum correction:

## Unresolved authority or source blockers
- None—checked against the bound sources and no unresolved blocker remains
```

When a blocker exists, replace the checked-none line with the exact conflict, evidence, impact, and bounded author decision.

Omit the optional supporting-source line when no supporting source is needed; if present, every item must be a live project-relative path@hash binding. Never bind the report itself, the navigation, waterline, arc ledger, or `drafts/00-draft-state.md`; those would create circular or mutable authority. An `A###` report uses `STRUCTURAL_UNIT`, a `V###` report uses `LONG-ARC_OR_VOLUME`, and a `BOOK` report uses `WHOLE-BOOK`. A report used for freeze must be a current file outside `reviews/history/`, be bound by its exact `reviews/...@<report-sha256>` value, be `PASS`, and contain no unresolved authority or source blocker. Its paired narrative report must use the same identity, scale, and range. For an arc, volume, or explicit-range freeze, that shared report range equals the frozen draft range; for a full-manuscript freeze, it instead covers the complete current working manuscript through the last draft.

## Incremental interval audit

At each configured locked-chapter interval, audit only the new direct range while preserving cumulative safety through explicit dependencies. Read the prior three to five chapters as boundary context; every earlier chapter linked by an open foreshadowing item, consequence, knowledge transfer, relationship state, object, quantity, replacement, or user instruction that affects the direct range; and the complete manifests, waterline, factual ledgers, current state, foreshadowing tracker, and continuity decisions. A passed prior audit is evidence of its range, not permission to ignore a newly relevant old source.

Use:

```markdown
# Incremental continuity audit
Audit mode: INCREMENTAL
Prior audited waterline: C###
Range: C###-C###
Verdict: PASS | REVISE | BLOCKED | AUTHOR_DECISION_REQUIRED

## Previous chain link
- Prior audit path, report SHA-256, through chapter, and verdict, or `None—first interval from C000`:

## Boundary context
- Preceding three to five chapters and hashes:

## Expanded earlier sources and open obligations
- Exact chapters, project entries, hashes, and reason each was reopened:

## Global state checks
- Manifest, waterline, factual ledgers, current state, foreshadowing, continuity decisions, numbering, and replacement history:

## Findings
- Conclusion — exact evidence — impact — minimum correction:
```

The direct ranges must form a continuous chain without gaps or overlap. When the locked pre-gate range is nonempty, seed it with this sole `LEGACY-ROOT` shape over exactly `C001` through `narrative_execution_gate_effective_from - 1`:

```markdown
# Legacy-root continuity audit
Audit mode: LEGACY-ROOT
Prior audited waterline: C000
Range: C001-C###
Verdict: PASS | REVISE | BLOCKED | AUTHOR_DECISION_REQUIRED

## Previous chain link
- Prior audit path, report SHA-256, through chapter, and verdict, or `None—first interval from C000`: `None—first interval from C000`

## Boundary context
- Preceding three to five chapters and hashes: C001 opening boundary; no preceding chapter exists

## Expanded earlier sources and open obligations
- Exact chapters, project entries, hashes, and reason each was reopened:

## Global state checks
- Manifest, waterline, factual ledgers, current state, foreshadowing, continuity decisions, numbering, and replacement history:

## Findings
- Conclusion — exact evidence — impact — minimum correction:

## Sources, hashes, and verified range
- Verified range and coverage: C001-C###
- Verified source bindings: `chapters/C001.md@<lowercase-64-sha256>; ...; chapters/C###.md@<lowercase-64-sha256>; manifest/chapter-hashes.sha256@<lowercase-64-sha256>; data/00-project-rules.md@<lowercase-64-sha256>; data/01-master-outline.md@<lowercase-64-sha256>; data/02-character-canon.md@<lowercase-64-sha256>; data/03-timeline-locations.md@<lowercase-64-sha256>; data/04-chapter-ledger.md@<lowercase-64-sha256>; data/05-foreshadowing-tracker.md@<lowercase-64-sha256>; data/06-current-state.md@<lowercase-64-sha256>; data/07-continuity-decisions.md@<lowercase-64-sha256>`

## Required dimensions
- [dimension]
  - Conclusion:
  - Exact chapter and project-file evidence:
  - Impact at this scale:
  - Minimum correction:

## Unresolved authority or source blockers
- Conclusion and exact evidence, or substantive confirmation that no blocker remains: None—checked the complete bound range and no unresolved authority or source blocker remains
```

This fenced block is the sole `LEGACY-ROOT` shape. Its exact common order is the title, then the four header fields shown, then `Previous chain link`, `Boundary context`, `Expanded earlier sources and open obligations`, `Global state checks`, and `Findings`; its exact scale-evidence order is then `Sources, hashes, and verified range`, `Required dimensions`, and `Unresolved authority or source blockers`. Each heading and named field occurs once, in that order. A `PASS` root may not carry `AUTHOR_DECISION_REQUIRED`, `RECALIBRATE`, `REVISE`, `BLOCKED`, `PENDING`, `PROPOSED`, `TBD`, or `UNKNOWN` as a dimension conclusion or correction. Its final field must use the exact checked-none sentence shown, with no qualifying suffix. Do not substitute the generic scale report, rename a field, move a scale section among the common sections, or add an alternate root shape.

`Range` and `Verified range and coverage` must be byte-identical `C001-C###`, where the endpoint is exactly `narrative_execution_gate_effective_from - 1`. `Verified source bindings` is one line whose items use exact `<project-relative-path>@<lowercase-64-sha256>` grammar and exact `; ` separators. Its complete and only ordered set is: every direct current `chapters/C###.md` in the verified range, once each in ascending chapter order; then `manifest/chapter-hashes.sha256`; then `data/00-project-rules.md`, `data/01-master-outline.md`, `data/02-character-canon.md`, `data/03-timeline-locations.md`, `data/04-chapter-ledger.md`, `data/05-foreshadowing-tracker.md`, `data/06-current-state.md`, and `data/07-continuity-decisions.md` in that order. At migration-root creation, every binding must resolve inside the controlling project and match the exact file bytes. After later chapters legitimately change the manifest or `data/00` through `data/07`, those mutable-source hashes remain the historical migration fingerprint protected by the root report hash and chain; current global files are checked by ordinary and incremental validation instead of being compared forever with their migration bytes. Each legacy chapter must still match its root-bound hash unless a formally approved append-only replacement record preserves those exact old bytes at its qualified-history path, links old to new without a gap, and ends at the current chapter hash. Unapproved prose drift, a changed root report, malformed chain, or missing, duplicate, extra, reordered, arbitrary-history, draft, or candidate binding invalidates the root.

Do not bind `data/08-archive-waterline.md` inside the root: that file binds the finished root in the opposite direction, so including it would create a report-hash cycle. Bind the root's path, SHA-256, through chapter, and `PASS` in `08-archive-waterline.md`, omitting the audit-base field; validation checks that reverse link separately. The first incremental report after it links the root with exactly `<report path> — <report SHA-256> — C### — PASS`; all four values are verified recursively, and that incremental direct range contains exactly `continuity_audit_interval` chapters. If an approved retrospective narrative-gate change moves the root endpoint, rebuild the root to the new `gate - 1`, preserve the superseded root as qualified history, and rebuild later chain links. Otherwise rebuild from the affected interval or run a new full audit when an earlier locked hash or retrospective ruling changes.
