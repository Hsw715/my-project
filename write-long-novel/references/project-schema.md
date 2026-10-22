# Long-novel project schema

Keep factual canon and narrative analysis in separate files. Approved chapter prose outranks both.

## Contents

1. Required layout, source provenance, and archive safety
2. Composition modes, review artifacts, and draft authority
3. Project rules, outline, characters, timeline, and factual ledgers
4. Narrative constitution, reader attraction, arc ledger, and narrative-pattern ledger
5. Conditionally activated narrative modules
6. Migration compatibility and optional platform profile

## Required layout

```text
novel-project/
├── 00_项目导航.md                       # single project entry and official-file registry
├── source/
│   ├── original-manuscript.<docx|md|txt> # imported-manuscript only
│   ├── normalized-manuscript.md          # imported-manuscript only
│   ├── source-audit.json                 # imported-manuscript only
│   └── provenance.md                     # born-digital only; start from templates/source-provenance.md
├── drafts/                              # provisional-manuscript only
│   ├── 00-draft-state.md
│   ├── C001.md                          # current working version only
│   └── history/                         # superseded snapshots, when any
├── chapters/
│   ├── C001.md
│   ├── C002.md
│   └── history/<replacement-id>/C###.md # exact superseded canon required by an approved replacement
├── data/
│   ├── 00-project-rules.md
│   ├── 01-master-outline.md
│   ├── 02-character-canon.md
│   ├── 03-timeline-locations.md
│   ├── 04-chapter-ledger.md
│   ├── 05-foreshadowing-tracker.md
│   ├── 06-current-state.md
│   ├── 07-continuity-decisions.md
│   ├── 08-archive-waterline.md
│   ├── 09-narrative-contract.md
│   ├── 10-arc-ledger.md
│   ├── 11-narrative-pattern-ledger.md
│   ├── 12-platform-profile.md           # only when a target platform is active
│   └── modules/                         # contains only activated modules
├── manifest/
│   ├── chapter-hashes.sha256
│   └── draft-hashes.sha256              # provisional-manuscript only
├── briefs/                              # approved routes; required execution brief for current-workflow, adopted, and serial rewrite targets
├── reviews/                             # one current report per required review kind; qualified history only
└── staging/
    ├── current-candidate/               # one temporary live-anchored complete candidate image
    ├── promotion.lock                   # temporary exclusive lock during promotion or recovery
    └── transactions/<id>/journal.json  # temporary durable promotion/recovery journal and backups
```

Treat the live project's `chapters/` as immutable approved text. Replace a chapter only after canon approval under the recorded `archive_mode` for that exact replacement scope, and record the replacement and effective range. In `serial-canon`, fix the one not-yet-approved chapter or range inside the live project's complete `staging/current-candidate/` image before review. Build that image without copying the live `staging/` tree. Through both candidate-validation stages, its candidate-local `staging/` directory contains only the required base anchor, `staging/live-base-waterline.sha256`; promotion state belongs to the live root, not inside this image.

The anchor has exactly two UTF-8/LF lines, including the final LF:

```text
<lowercase-64-sha256>  data/08-archive-waterline.md
<lowercase-64-sha256>  approval-surface
```

The first digest hashes the complete live `data/08-archive-waterline.md` bytes at candidate construction. The second hashes this UTF-8/LF payload: one line `<file-sha256>  <project-relative-path>` for `data/00-project-rules.md`, `data/01-master-outline.md`, `data/09-narrative-contract.md`, and `data/10-arc-ledger.md` in that order, followed by every direct canonical `briefs/A###-route-comparison.md` in filename order, with a final LF after every line. Hash the payload bytes, not normalized text. A later live change to any anchored file makes the candidate stale even if somebody copies the new live bytes into the old candidate; rebuild the candidate and all input-bound reviews instead.

A detached `/tmp/.../staging/current-candidate/` or other independently rooted copy is not a legal candidate: validation derives the live root from the fixed descendant path and compares both stored anchors, the live manifest, and every locked chapter outside `--candidate-scope` with that live root. The candidate's `data/00-project-rules.md`, `data/01-master-outline.md`, and `data/09-narrative-contract.md` remain byte-identical to live in both stages. The live `data/10-arc-ledger.md` must already contain every approved arc plan and route reference. Only an arc whose planned range intersects the exact candidate scope may change `Actual progress`, activated-module movement, or boundary-audit result values; every other arc remains byte-identical. Apart from those permitted values, each governing arc section—including its heading, field order, unknown lines, approval evidence, and forbidden deviations—also remains byte-identical to live. Each canonical route artifact must already exist in live and remain byte-identical in the candidate. A candidate cannot create or enlarge direction, drafting, route, archive, gate, or approval authority, and cannot mint `authority=USER`; approve and persist an authority change in live first, then rebuild the candidate.

When live `current_direction_scope` is a parseable `C###-C###`, it must contain the candidate scope and each governing planned arc range. Candidate prose may occupy its proposed future `chapters/` path only inside the image; it is not canon, and preapproval validation retains the live prior `verified_through`, `canon_approval_scope`, `canon_approval_recorded_on`, and `current_workflow_adopted_chapters`. Actual candidate-versus-live prose differences below either gate form a temporary pending-adoption set; unchanged scope members do not. Validate with `scripts/validate_project.py staging/current-candidate/ --candidate-scope C###-C###`; after exact-scope approval, union only that pending set into the adopted set, change the other approval-dependent fields, and validate with `--candidate-scope C###-C### --promotion-ready` against the same stored anchors. Do not place candidate prose or reports in the live `chapters/` or `reviews/` directories before promotion. Never promote or register `staging/live-base-waterline.sha256`; it is candidate-local temporary operational state, not an official file, navigation entry, history version, or transaction target.

When replacing a locked chapter, preserve its exact live bytes inside the candidate first at `chapters/history/<replacement-id>/C###.md`; that path and hash are the frozen in-scope base-old anchor. Before approval, bind it only in section A when the Writer reads it and in pending replacement material; do not append an `approved_replacement` event yet. Preapproval and promotion-ready validation must compare that old hash and bytes with the current live chapter, so any in-scope live drift makes the candidate stale rather than appearing to be its intended change. Promote the history path in the same transaction as the replacement. Section A must not point to `chapters/C###.md` after that candidate path contains the new text. Only current or qualified-history prose may appear in the Writer-authorized list. Inside a serial candidate, a history source is qualified only when the same path and exact bytes already exist in the live project, or when it is the exact live-old chapter copy for a genuinely changed locked chapter inside the current approved candidate scope. A candidate-created arbitrary history path, a changed copy of live history, a draft-history path absent from live, or a live-old copy outside the approved replacement scope cannot become Writer input or a cold-reader prose source merely by matching the history pathname grammar. Data, briefs, reviews, a future output target, and any path whose bytes do not yet exist are never Writer-readable prose. Replacement history is immutable evidence, not current canon: do not include it in `manifest/chapter-hashes.sha256`, the current chapter collection, or the navigation's current-canon group.

Record one append-only event for every actually changed locked chapter, in candidate-scope chapter order, using exactly one of these two authority forms: `approved_replacement: C020 | old=<lowercase-64-sha256> | new=<lowercase-64-sha256> | history=chapters/history/<replacement-id>/C020.md@<old-sha256> | scope=C020-C022 | authority=USER | approved-on=YYYY-MM-DD` or the same line with `authority=AUTOMATIC-WITHIN-EXPLICIT-ARCHIVE-SCOPE`. No other authority token is valid. `USER` means the user actually approved the exact replacement scope and frozen hashes. `AUTOMATIC-WITHIN-EXPLICIT-ARCHIVE-SCOPE` is valid only when `archive_mode: automatic-when-explicitly-authorized`, the project has a valid prior `automatic_archive_authorized_on`, and `automatic_archive_scope` is an exact parseable `C###-C###` string byte-equal to the event's `scope`; containment, a broader range, a named arc, direction delegation, or composition mode is insufficient. Its `approved-on` date cannot precede `automatic_archive_authorized_on`. The history hash must equal `old`, its bytes must equal the live pre-replacement chapter, `new` must equal the proposed current chapter, and `scope` must equal the approved candidate scope. Before approval, the candidate's replacement-event sequence must be byte-identical to live; only promotion-ready preparation may append exactly one event for each changed locked chapter, dated to the canon approval and backed by its exact authority form. Never add an event for an unchanged chapter, rewrite or remove an earlier event, or use a temporary transaction backup as the only old-prose copy.

In provisional mode, `chapters/` may remain empty until promotion or may contain an earlier approved canon while later work remains in `drafts/`. Never infer that a matching filename in `drafts/` supersedes its canonical counterpart.

Keep the required project layer small. The one root navigation file and data files `00` through `11` remain the core; `12` and files under `data/modules/` exist only when their activation conditions are met. An inactive optional module is not a missing-file error. Do not create a parallel navigation file or a second directory tree merely to rename an existing valid project layout.

Where this skill names a file in `templates/`, use that file as the sole shape for the artifact it names. For validation-bound ledgers or reports whose schema is embedded in this reference or the review-gate references, preserve that exact field shape instead of inventing an alternative. Keep required fields and use the approved inactive form rather than deleting them. Only a field explicitly marked optional in a nonvalidated advisory card may be removed. Use `UNKNOWN — <missing evidence>` when evidence is absent and `NOT-APPLICABLE — <reason>` when an entity type cannot carry the field; neither is interchangeable with an inactive project choice. Never turn headings or rows into a sequence of prose paragraphs.

## Authoritative path safety

Apply this single path-safety rule before reading or validating content in either a live project root or its fixed candidate image. Every authoritative surface must be made from real, non-symlink directories and regular non-symlink files: the root `00_项目导航.md`; `source/`, `drafts/` when active, `chapters/`, `data/`, `manifest/`, `briefs/`, and `reviews/`; and every file or directory component below them. Reject a symlink at the leaf or at any component between the controlling project-image root and the target even when it resolves back inside that root. In particular, a live authoritative path may never resolve or alias into `staging/current-candidate/`, and `staging/current-candidate/` itself must be a real directory rather than a link. The live `staging/` tree and candidate-local `staging/` tree are operational surfaces governed only by the candidate and transaction protocols above; they cannot become an alternate source of canon or satisfy an authoritative-file requirement. An encoding exemption, hash match, fixed candidate location, or successful resolution does not relax this no-symlink rule.

## Single project navigation

Use the existing navigation's opening block to surface the current reading entry, any actual author decision needed, and the next task in plain Chinese. Keep the complete official registry below it for lookup and verification. Decision pointers are presentation only, not a new approval field or report; keep each existing required control field single and retain the same paths and validation obligations.

Maintain exactly one root `00_项目导航.md`, initialized from `templates/project-navigation.md`. It is a router, not a second canon or plot summary. Record the project goal, current stage, current official version or governing snapshot, last-updated date, current main entry, next task, and one registry row for every current official file or manifest-governed file group. Every registry row must name a concrete purpose, `CURRENT` status, current version or effective range, and valid last-updated date. Register the canonical chapter collection through `manifest/chapter-hashes.sha256`; do not copy every chapter fact into the navigation. A `source/` group row is permitted only because source-mode validation separately enforces that group's exact controlled contents; otherwise register exact source files. When provisional mode, a platform profile, a persisted brief, or an optional module is active, register its single controlling entry or manifest-governed group. Update navigation in the same staged transactional promotion whenever the official file set, current snapshot, waterline, or main entry changes.

## Composition modes and draft authority

Record exactly one `composition_mode` in `00-project-rules.md`:

- `serial-canon`: a chapter enters the live project's `chapters/` only after every required review and canon approval under the recorded `archive_mode`. A proposed path inside `staging/current-candidate/` is the sole preapproval exception and has no canonical authority. Canonical ledgers, hashes, and the waterline may advance only after approval.
- `provisional-manuscript`: current prose lives in `drafts/` and may be reordered, replaced, split, merged, or globally revised. Working approval means “usable for continued drafting,” not canon approval. Canonical ledgers and the canonical waterline do not advance until a named range receives canon approval under the recorded `archive_mode` and is transactionally promoted; exact-scope automatic approval is valid only when the user explicitly authorized it in advance.

For `provisional-manuscript`, maintain `drafts/00-draft-state.md` with the current draft range, current version and hash of each draft, working-approval state, provisional facts needed by later drafts, unresolved proposals, and the last reviewed draft snapshot. Each of its five leading control fields occurs exactly once. Its composition-authority value is exactly `provisional-manuscript`, its canon-base value is exactly the canonical waterline `C###`, and its history location is exactly `drafts/history`; the current range and snapshot exactly match the controlling direct drafts and remain empty only when no draft exists. The project rules must record `provisional_authorized_on: YYYY-MM-DD` for the named draft range. Prefix draft-only evidence with `D-C###@<short-hash>` and never cite it as approved canon. Start it from `templates/draft-state.md`. Preserve a superseded draft under `drafts/history/<checkpoint>/` only when it was working-approved and used by dependent work, reviewed by the author, cited by a formal decision, or replaced canon; unused internal failed rounds do not require permanent copies. If the Writer must read such a qualified old draft while rewriting the same current target, preserve the old bytes at that durable history path before dispatch and authorize its exact path/hash in section A. Files directly under `drafts/` remain the one controlling snapshot. Never delete existing history during migration or cleanup without an inventory, proposal, and explicit user approval.

Compute the current draft-snapshot SHA-256 from the UTF-8 lines `C### <full-draft-sha256>\n`, sorted by chapter number. Record that digest in `Last reviewed draft snapshot`. In the current draft index, use one row per direct `drafts/C###.md`, put that chapter's hash in the same row, mark usable drafts `WORKING_APPROVED`, and ordinarily bind `continuity=PASS; narrative=PASS; line-and-voice=PASS` to that row. At and after `reader_pull_review_effective_from`, also bind `reader-pull=STRONG_PULL` or `reader-pull=SUFFICIENT_PULL`. A changed draft hash invalidates the row and the snapshot. The limited working-checkpoint exception below changes which reviews are due, never which prose or Writer input the snapshot names.

### Working-review cadence

`working_review_cadence: chapter | structural-unit` is one optional project rule. Its absence means `chapter`, including in an existing project; a workflow update never changes a project's composition mode or cadence by implication. `chapter` completes the required reviews before a chapter becomes a working-approved dependency. `structural-unit` is available only within an explicitly authorized `provisional-manuscript` draft range and an approved, bounded structural-unit plan. It allows sequential discovery across that unit before the narrative, line-and-voice, and cold-reader reports are due. It grants no new direction, retrospective, or canon authority.

For that cadence, use `scripts/validate_project.py <project-root> --working-checkpoint` only while the latest started approved structural unit is incomplete and the last current draft precedes its planned endpoint. Only drafts inside that one unfinished unit may defer reviews; all earlier completed units and locked chapters keep their full applicable obligations. Each deferred row must remain `WORKING_APPROVED` and use `continuity=PASS; narrative=DEFERRED; line-and-voice=DEFERRED`, adding `reader-pull=DEFERRED` when cold review is active. Use either that whole deferred set or the ordinary fully accepted row; do not mix pending and passed deep reviews in one row. The deferred report paths must be absent from the current report set; retain a superseded report only under the existing qualified-history rule. A failed or stale current report cannot be disguised as `DEFERRED`: first resolve any substantive finding that affects facts, authority, or later dependencies, preserve required evidence, and do not delete an adverse opinion to conceal the problem. `DEFERRED` is a scheduling state, never a review verdict or evidence that the chapter attracts readers. Exact continuity reports, current prose and Writer-input hashes, approved direction, provisional facts needed by the next chapter, and all other nondeferred validation requirements remain mandatory. `Last reviewed draft snapshot` binds this factual working checkpoint; its name does not imply completion of the deferred reviews.

The working check cannot prepare a freeze, validate a serial candidate, authorize promotion, or substitute for ordinary project validation. Leave the existing freeze-range and boundary-review fields empty. Once the unit's closing chapter exists, complete narrative revision, line-and-voice review, and then fresh cold reading for the stabilized complete unit, retaining the existing exact per-chapter report shapes and current hashes. Complete its boundary audit and run ordinary validation before starting the next unit, seeking canon approval, or freezing any range. Ordinary validation always requires all applicable chapter reviews; an unfinished unit with deferred reviews can pass only the explicit working-checkpoint entry. The benefit comes from scheduling deep review after a coherent writing span, not from removing final safeguards.

Promotion from provisional to canon must:

1. name the exact chapter range and draft hashes being frozen;
2. rerun continuity and narrative review across that range and its boundaries, then validate the frozen provisional snapshot with all required briefs, Writer-input hashes, reports, and ledgers;
3. prepare and digest the exact source-to-canon target mapping, intended `ADD`/`REPLACE`/`REMOVE` inventory, qualifying-history plan, and retirement of promoted drafts, without constructing or pretending to validate future canon-approval fields;
4. obtain canon approval under the recorded `archive_mode` for the exact source draft hashes, target mapping, and proposed transaction-inventory digest; working approval alone never qualifies;
5. after approval, mechanically construct the complete canonical after-set from only those approved inputs, fill approval-dependent fields, and validate it as an ordinary complete project. Any changed prose, A/C input, report, source-to-target mapping, or proposed inventory requires renewed affected review and approval;
6. promote that validated after-set through the recoverable locked logical transaction below, with hashes and canonical waterline inside the same target inventory rather than advanced afterward. Any remaining drafts must begin at the new waterline plus one; qualifying promoted snapshots move to `drafts/history/`, and `drafts/00-draft-state.md` plus `manifest/draft-hashes.sha256` must describe only the remaining current draft set.

Retiring a promoted direct draft does not rewrite its already approved execution brief or reports. The sole missing-path surrogate is exact: an absent, non-symlink `drafts/C###.md@<hash>` binding may resolve to the regular, non-symlink `chapters/C###.md` only when the bytes match that hash and the same chapter's persisted execution brief still names `drafts/C###.md` as its historical target. This applies to the brief's authorized prior-prose inputs and to core and cold-review source bindings after one-to-one promotion. It never authorizes another chapter number, a changed hash, an existing or symlinked draft path, arbitrary missing evidence, or a future target. All other bindings must resolve to their named existing regular file.

Changing composition mode requires explicit user approval. A mode change never promotes, demotes, or rewrites prose by implication.

## Archive waterline and hashes

Record `source_audit_status`, the normalized-source SHA-256 when source mode is imported, `verified_through: C###`, `canon_approval_scope: C###-C###`, `canon_approval_recorded_on: YYYY-MM-DD`, `workflow_gate_baseline`, `current_workflow_adopted_chapters`, `legacy_writer_input_v1_chapters`, the migration-only `legacy_root_initial_validation` when applicable, the latest required continuity-audit path and SHA-256, audit base, audit-through chapter, verdict, and every approved replacement. Each singleton field occurs at most once. The approval scope must cover the exact current locked range; the date records when the waterline most recently verified that authority, not a claim that every chapter was approved on one day. For born-digital work, record exactly `source_audit_status: NOT-APPLICABLE`; do not include a normalized-source hash or any imported-source artifact. Hash the complete UTF-8 bytes of each approved `chapters/C###.md` file. Keep `manifest/chapter-hashes.sha256` in exact chapter-number order and use lowercase 64-character hashes, exactly two spaces, and canonical paths such as `<sha256>  chapters/C001.md`. Treat a hash, order, grammar, or path mismatch as a blocker.

Write the current activation floor in this exact form:

```markdown
workflow_gate_baseline: reader-pull=forward-migration@C045 | narrative-execution=forward-migration@C045 | recorded-on=2026-09-03
```

For a new project, both components are `new-project@C001`; for migration, initially record the two actual forward boundaries. `workflow_gate_baseline` is the current, history-backed effective floor, not a second configuration or an immutable copy of the initial values. Its two basis/chapter pairs must exactly equal the two current project-rule gates, and `recorded-on` is the date this combined floor became effective. Waterline advancement never changes it. Only explicit author-approved retrospective scope may move the applicable component earlier, never later; update that gate, its retrospective approval date, and the matching baseline component in one transaction. Preserve the prior baseline and exact approval evidence in version history. A baseline/current mismatch, a later chapter than any historical floor, a missing approval date, or a loss of history is a blocker. Static validation proves the current cross-file match; the no-later historical claim is verified against the preserved transaction or version history and must not be represented as cryptographically provable from the current files alone.

Record the persistent pre-gate adoption set in exactly one of these forms:

```markdown
current_workflow_adopted_chapters: NONE
current_workflow_adopted_chapters: C012,C019
```

Use uppercase `C###`, ascending order, no duplicates, and no whitespace around commas. Add a chapter only when its prose is materially revised below either current gate within an approved serial candidate. Never remove an ID, and never infer adoption merely because a legacy entry resembles the compact template. The approved candidate and project version history provide the traceable addition record; static validation checks the current set and its required artifacts, while append-only history is a transaction/version-history check. Every listed chapter permanently requires the current compact narrative entry, one execution brief, and all four text-and-input-bound current reports, including the strict cold shape.

Record the one-time V1 compatibility inventory with the same exact `NONE` or sorted `C###` comma-list grammar:

```markdown
legacy_writer_input_v1_chapters: NONE
legacy_writer_input_v1_chapters: C012,C019
```

List only locked briefs that genuinely lacked the V2 approval-surface field when this workflow revision was adopted. At inventory time every listed chapter must resolve to such a brief; a candidate preserves the value exactly. The list is permanent historical provenance, not a demand that the current brief remain V1: a later legitimate V2 upgrade leaves the ID in place, and adoption permanently disables V1 compatibility for that chapter. Never add a chapter later, never list a draft or new candidate, and never use the list to excuse a deleted V2 field. The validator treats an absent field as `NONE` only for compatibility with projects not yet migrated; initial membership, later immutability, and any V1-to-V2 lifecycle remain transaction/version-history evidence.

When provisional mode is active, keep draft hashes separately in `manifest/draft-hashes.sha256`, using the same lowercase-hash, two-space, exact-path, and chapter-order grammar. A draft hash change invalidates only reviews and briefs tied to that draft snapshot; it does not alter canon. Never advance `verified_through` from provisional prose.

When a provisional project has no locked chapters yet, record the canonical waterline as `verified_through: C000`. The draft range and its verification state belong only in `drafts/00-draft-state.md`.

Promotion is a recoverable locked logical transaction, not a filesystem-wide atomic rename. This section is the sole lock, journal-state, and recovery-validation specification; other files only invoke it. Before changing any authoritative path, acquire the exclusive `staging/promotion.lock`, recheck the approved staged after-set against its recorded live base, preserve the prior bytes, prepare hash-verified same-filesystem temporary siblings, and durably create the matching journal.

`staging/promotion.lock` is UTF-8 with LF endings and contains exactly `<transaction-id>\n`: one ID line, its final LF, and no BOM, whitespace, label, or second line. `<transaction-id>` must match `[A-Za-z0-9][A-Za-z0-9._-]{0,127}`. The only matching journal path is `staging/transactions/<transaction-id>/journal.json`. Its minimum control envelope is a JSON object containing `transaction_id` with that exact string and `state` with exactly one of `PREPARED`, `COMMITTING`, `COMMITTED`, or `ROLLED_BACK`; a missing, non-string, unknown, or mismatched control value is malformed. The durable transaction payload additionally records approval authority and date, exact approved scope, after-set digest, every approved text and Writer-input hash, every authoritative dependency and write target's live base hash, and every `ADD`, `REPLACE`, or `REMOVE` target with before/after hashes plus restorable backup and temporary paths. Transaction execution and recovery must reject a nonterminal journal whose payload cannot finish or restore its complete inventory; the validator's transaction-state preflight parses the minimum control envelope and project state, not that implementation-specific payload.

Create and flush the journal as `PREPARED` before any post-approval resumable pause, or require approval again after a session boundary. Any dependency or target base drift aborts promotion; only listed targets may be replaced, so an unchanged live authority file is never overwritten from a stale complete image. The target inventory includes prose, qualified histories, briefs, reports, ledgers, canonical and draft manifests, gate/adoption fields, waterline, navigation, and promoted-draft retirement wherever affected. Durably change `state` to `COMMITTING` before the first target replacement.

The only usable default state is `IDLE`: no lock and no nonterminal journal. A retained `COMMITTED` or `ROLLED_BACK` journal without a lock is terminal evidence and does not block. Every normal validator call must block with recovery required when it encounters a parseable `ACTIVE` pair—exactly one lock and exactly one same-ID `PREPARED` or `COMMITTING` journal—or any illegal control state. Illegal control states include a lock without its same-ID nonterminal journal, a nonterminal journal without its lock, mismatched IDs, more than one nonterminal journal, a lock paired with a terminal journal, a malformed lock or journal control envelope, or an unknown state. Candidate validation applies this same preflight to the live root as well as the candidate path; a candidate cannot bypass a live transaction.

Only the transaction owner recovering that exact pair may run `scripts/validate_project.py <live-project-root> --transaction-recovery-id <transaction-id>` to validate the installed live after-set before terminalization. The supplied ID must match the sole active lock and journal; the flag with no active pair, a different ID, a candidate root, or an illegal transaction shape remains blocked. This flag does not authorize ordinary reading, drafting, approval, a second transaction, or mutation by the validator. After every target is installed, use that controlled validation, durably mark the journal `COMMITTED`, and only then release the lock. On interruption or failure, compare every target with the journaled hashes and deterministically finish a completely installed valid after-set or restore the complete before-set from saved bytes, validate through the same recovery entry, mark `ROLLED_BACK`, and release the lock. Retain a terminal journal as immutable transaction evidence according to project retention policy, or remove it only after its terminal state and any required evidence are durably preserved. A hash list without restorable prior bytes is not rollback. The protocol never renames `staging/current-candidate/` onto its parent, and `drafts/00-draft-state.md` never owns the active transaction phase.

## Review artifacts

From `narrative_execution_gate_effective_from`, for every chapter in `current_workflow_adopted_chapters`, and for every serial candidate's actually changed pre-gate pending-adoption chapter, keep the required execution brief and latest mandatory core reports for every current locked or controlling provisional chapter at the paths below. Only the unfinished provisional-unit working checkpoint defined above may temporarily defer its narrative, line-and-voice, and cold reports; it never defers the execution brief or continuity report:

- `reviews/C###-continuity.md`
- `reviews/C###-narrative.md`
- `reviews/C###-line-voice.md`
- `reviews/C###-reader-pull.md` independently from `reader_pull_review_effective_from` onward

The continuity, narrative, and line-and-voice reports must contain `Verdict: PASS`. The reader-pull report must contain `Verdict: STRONG_PULL` or `Verdict: SUFFICIENT_PULL`; `STRONG_PULL` is not required. Every current-workflow, recorded-adopted, or candidate pending-adoption report must include both `Text SHA-256: <full hash>` and `Writer-input snapshot SHA-256: <full hash>` matching the exact chapter and the required `briefs/C###-execution-brief.md`. From the later of `reader_pull_review_effective_from` and `narrative_execution_gate_effective_from`, the reader-pull report must conform to the sole strict schema and byte-integrity specification in `templates/reader-pull-review.md`; recorded or pending adopted chapters use that strict shape regardless of their number. Preserve any valid report before its applicable forward gate, but do not require a migrated project to fabricate missing reports or execution briefs for unchanged earlier locked prose outside the adopted set. A chapter materially revised below either gate in a preapproval serial candidate is pending adoption: keep the candidate's persisted adopted set identical to live while giving that changed chapter the current compact narrative entry, required brief, and all four current reports. Only after exact-scope canon approval may promotion-ready preparation add the actual changed chapter to the monotone adopted set; an unchanged scope member is never added. The migration's complete-range continuity and narrative profiling establish the unchanged legacy baseline without creating per-chapter current reports for old prose. Keep both cold-review phases in one report and never create a separate blind-pass artifact. Preserve a superseded report in `reviews/history/<checkpoint>/` only when it validated canon or a working-approved dependency, was reviewed by the author, or was cited by a formal decision; an unused internal failed round need not become permanent history. No report for an old text or Writer-input hash may validate a new snapshot.

At every configured continuity-audit waterline, record the latest link in the incremental chain:

```markdown
latest_required_continuity_audit: reviews/AUDIT-C001-C010-continuity.md
latest_required_continuity_audit_sha256: <full lowercase SHA-256>
latest_required_continuity_audit_base: C000
latest_required_continuity_audit_through: C010
latest_required_continuity_audit_verdict: PASS
```

For the next interval, use `reviews/AUDIT-C011-C020-continuity.md`, record base `C010`, and continue without gaps or overlap. Every incremental direct range contains exactly `continuity_audit_interval` chapters. The report must contain `Audit mode: INCREMENTAL`, `Prior audited waterline: C010`, `Range: C011-C020`, `Verdict: PASS`, the preceding three-to-five-chapter boundary context, every earlier source and open obligation expanded because the new range depends on it, and confirmation that manifests, waterline, factual ledgers, current state, foreshadowing, and continuity decisions were checked globally. Its previous-chain field uses exactly `<report path> — <report SHA-256> — C### — PASS`; path range end, explicit through chapter, hash, file contents, range, and verdict must agree. A new project whose narrative gate is `C001` uses base `C000` and the exact first-interval sentinel from `review-gates.md`.

Whenever the locked range before `narrative_execution_gate_effective_from` is nonempty, one passed full-prefix report from `C001` through exactly `narrative_execution_gate_effective_from - 1` must seed the chain, regardless of interval length. It must use the sole explicit `LEGACY-ROOT` report shape and source-binding grammar in `references/review-gates.md`; bind its path and SHA-256 in the waterline, record its through chapter and `PASS`, and omit `latest_required_continuity_audit_base`. Run the one bootstrap check only on the live project root with `scripts/validate_project.py <project-root> --initialize-legacy-root`; this mode rehashes the complete root source set and may be used only while `legacy_root_initial_validation` is absent. After it succeeds, record exactly `legacy_root_initial_validation: reviews/AUDIT-C001-C###-continuity.md@<lowercase-64-sha256> — verified-on=YYYY-MM-DD`, using that root's exact path and hash, then rerun ordinary complete validation before any further drafting. The bootstrap flag is forbidden for a candidate, promotion-ready check, transaction recovery, or retrospective gate change and is not a substitute for the second ordinary validation. Never duplicate or rewrite the attestation to mask drift. Its credibility depends on the locked transaction and version history; a static validator can verify the current binding and bootstrap source hashes but cannot cryptographically prove private review cognition. A normal validation never permits a missing or malformed root attestation. The next audit becomes due after exactly one configured interval of locked canon; unapproved drafts affect whether the migration root is required but do not advance that cadence. If an approved retrospective narrative-gate move changes the root endpoint, rebuild the root to the new `gate - 1`, preserve the superseded root as qualified history, and rebuild the attestation plus every downstream incremental link inside the same authorized transaction; then run ordinary validation without the bootstrap flag. A later volume, freeze, or whole-book full-prefix audit is additional scale evidence and never silently replaces this root or the incremental pointer.

## Project rules and authority

Record:

- title, genre, subgenre, target platform, and serial or complete-work mode;
- `source_mode: imported-manuscript | born-digital`;
- narrative person, viewpoint, tense, tone, chapter-length range, and title format;
- pacing profile, romance intensity, dialogue style, prohibited devices, content restrictions, historical sensitivity, and user preferences;
- `composition_mode: serial-canon | provisional-manuscript`;
- for provisional mode, `authorized_draft_range: C###-C###`, `provisional_authorized_on: YYYY-MM-DD`, `freeze_scope: arc | volume | full-manuscript | explicit-range C###-C###`, and `working_approval: <exact meaning and dependency scope>`;
- optional `working_review_cadence: chapter | structural-unit`, governed solely by the working-review cadence section above; absence means `chapter` and `structural-unit` requires explicitly authorized provisional composition;
- `direction_mode: approve-each-arc | approve-major-change | delegated-within-outline`;
- `current_direction_scope` and `current_direction_approved_on: YYYY-MM-DD` for the direction currently governing new work; under `delegated-within-outline`, the scope must be exactly one parseable `C###-C###` range;
- `archive_mode: explicit-approval | automatic-when-explicitly-authorized`;
- when direction is delegated, `direction_delegation_scope: C###-C###` and `direction_delegation_date: YYYY-MM-DD`;
- when archive approval is automatic, exact `automatic_archive_scope: C###-C###` and `automatic_archive_authorized_on: YYYY-MM-DD`; promotion requires that range to equal the complete candidate scope, not merely contain it, whether the candidate appends chapters, replaces locked chapters, or does both;
- configurable `mini_arc_window` with a default of `3-5` chapters;
- `reader_pull_review_basis: new-project | forward-migration | author-approved-retrospective`;
- `reader_pull_review_effective_from: C###`; use `C001` with `new-project`, the next unwritten chapter or first controlling provisional draft with `forward-migration`, and an explicitly approved earlier start boundary with `author-approved-retrospective`; for that retrospective basis also record `reader_pull_retrospective_approved_on: YYYY-MM-DD`;
- `narrative_execution_gate_basis: new-project | forward-migration | author-approved-retrospective`;
- `narrative_execution_gate_effective_from: C###`; use `C001` for a new project, the next unwritten chapter or first controlling provisional draft for workflow migration, and an explicitly authorized earlier start boundary for retrospective application; for that retrospective basis also record `narrative_execution_retrospective_approved_on: YYYY-MM-DD`. Strict cold-block integrity begins at the later of the two effective chapters, while arc coverage and route binding begin only at this narrative-execution gate;
- `continuity_audit_interval`, default `10` approved chapters;
- narrative and platform recalibration interval, or `volume-boundary`;
- the exact scope and date of any delegated choice or automatic approval.

Do not infer archive authority from direction authority.

When a promotion actually uses automatic archive authority, its configured scope must equal the complete candidate scope; otherwise obtain explicit user approval. Replacement records expose their authority and can be checked mechanically. A pure append currently has no separate per-promotion authority field, so static validation cannot distinguish an exact-scope automatic approval from a user-approved fallback; that distinction remains bound by the approval interaction, transaction journal, and version history until a unified approval-event record is introduced. Never claim automatic authority merely because the project mode permits it.

The two gate basis/chapter pairs in project rules must exactly match the current two components in the archive waterline's `workflow_gate_baseline`. An approved retrospective change updates the applicable rule fields, approval date, and baseline in the same locked transaction; no current or historical gate may move later. `current_workflow_adopted_chapters` belongs only to the waterline and is never reconstructed from rules, report presence, or ledger shape.

For `imported-manuscript`, preserve exactly one `original-manuscript.<docx|md|txt>` source plus `normalized-manuscript.md` and `source-audit.json`; keep no other direct source artifact. The preserved original alone is exempt from UTF-8 decoding because it may be binary or retain its source encoding, but it remains subject to the sole authoritative path-safety rule above. The audit report must bind both `source_original_sha256` to the preserved upload and `normalized_sha256` to `source/normalized-manuscript.md`; audit extracted Markdown with `scripts/audit_novel.py` and pass the preserved upload through `--source-original`. For `born-digital`, keep only `source/provenance.md`, created from `templates/source-provenance.md` with a non-placeholder originating user brief, `Recorded on: YYYY-MM-DD`, and authority; do not manufacture an imported source, source audit, or normalized-source hash. A fully initialized born-digital `serial-canon` project may validly remain at `C000` before its first chapter is drafted.

## Master and volume outline

Record the premise, intended ending or closure logic, governing dynamic or conflict, renewable reader-return engine, promise and payoff ladder, character modes and trajectories where active, volume or structural-unit objectives, milestone passages, fixed reveals, optional outcomes, and forbidden deviations. Distinguish approved facts from proposals.

Prefer outcome ranges over ordered scene lists. Mark which items are fixed results, which are flexible routes, and which require renewed approval. Apply `narrative-design.md`'s major-character trajectory guidance here: retain the relevant intended terminal states and intermediate prerequisites within the existing trajectories and milestones, identifying author-fixed direction versus editorial proposals and flexible execution. Link to the character and arc records rather than duplicating a second endgame plan. A future commitment remains planning, not established canon.

## Character canon and engine

For each character record factual fields with chapter evidence:

- names, aliases, age, appearance, occupation, family, and relationships;
- abilities, limitations, possessions, documents, and evidence held;
- public information, private information, and current knowledge;
- current emotional and relationship state;
- first appearance and last confirmed source chapter.

Record narrative-engine fields as analysis, citing supporting chapters:

- narrative weight and mode;
- external want and internal need;
- wound and mistaken belief;
- fear, temptation, shame trigger, and non-negotiable boundary;
- first instinct under pressure and habitual defense;
- competence, blind spot, and tolerated forms of loss;
- voice rhythm, address habits, evasion method, and verbal taboos;
- relationship-specific masks or behavior changes;
- current stage objective, private objective, independent objective, and arc pressure;
- habitual means, failure response, lying pattern, help-seeking pattern, and apology or repair pattern when evidenced;
- observation filter, offstage action, and inertia that remains difficult to change;
- self-description, inadmissible truth, blame model, and the gap between claimed motive, observed conduct, and consequence when relevant;
- evidence required for a believable change in behavior.

Choose a character mode from observed function, not from a universal growth ideal:

- `GROWTH`: beliefs or strategies change through accumulated pressure;
- `REVELATION`: the story progressively exposes an already-present nature;
- `EROSION`: pressure narrows or degrades the character;
- `STEADFASTNESS`: the character pays increasing costs to preserve a value or identity;
- `STABLE-TEST`: a stable bias generates varied trials or relationship effects;
- `RELAY`: the character temporarily carries and then transfers narrative focus;
- `TYPE`: deliberate social, comic, allegorical, or genre concentration;
- `COLLECTIVE` or `MIXED`: agency belongs to a group or combines modes.

Modes are descriptive, not quality ranks. Do not invent a wound, private goal, therapeutic need, or transformation for a stable, relay, type, or minor character merely to fill the schema. For such characters, the minimum may be mode, dramatic or social function, decision bias or invariant, relationship position, voice evidence when they speak, and entry, exit, or focus-transfer conditions. Use `UNKNOWN — <missing evidence>` for an unsupported claim. Use `NOT-APPLICABLE — <reason>` only when that entity type cannot carry the field; for an optional narrative dimension the entity could carry but the approved project does not activate, use `None—not active under the approved constitution — <reason>`.

Do not reduce voice to a catchphrase. Treat a claimed change as valid only when the selected mode requires change and the prose supplies accumulated pressure, a trigger, and consequences. Use `templates/character-engine.md` as a compact per-character shape, applying the character-presence guidance in `narrative-design.md` through its existing fields. Personal appetites, stable dispositions, and specific pairings belong here when relevant; do not create a parallel personality dossier or treat every trait as a repair target. Activate `templates/voice-matrix.md` for central or recurring speakers when several voices must be compared, dialogue interchangeability has been flagged, or relationship-specific registers are structurally important; do not create one for every minor figure.

Within the existing character engine's `Movement standard`, record the stable core and intended terminal state in `What may change, be revealed, erode, or remain stable`, the backward prerequisites in `Pressure and evidence required`, and established support versus gaps in `Current evidence and counterevidence`. Cite actual prose for evidence and author/design sources for future plans. Use this for major trajectory-bearing figures at their relevant horizon; do not enlarge every minor or typed character into a full arc or create mandatory new fields.

## Timeline and locations

Use dated or relative events with chapter sources. Record travel time, season, day or night, elapsed time, simultaneous events, ownership, layout, access limits, and scene-changing damage.

## Factual chapter ledger

Use one factual entry per approved chapter:

```markdown
## C027 — Chapter title
- Time and location:
- Viewpoint:
- Key events:
- Character state changes:
- New canon facts:
- Money, objects, documents, inventory, and quantities:
- Knowledge gained or concealed:
- Foreshadowing introduced: F###
- Foreshadowing resolved: F###
- Closing state and next constraint:
- Evidence: C027
```

Keep this ledger factual. Do not place theme, quality judgment, or inferred motivation here.

## Foreshadowing tracker

Use stable IDs:

```markdown
## F001 — Short name
- Introduced: C004
- Evidence:
- Intended question:
- Related characters or objects:
- Earliest valid payoff:
- Latest recommended payoff:
- Status: OPEN | DEVELOPING | RESOLVED | ABANDONED-BY-USER
- Development evidence:
- Resolution evidence:
```

Do not mark a clue resolved merely because a character noticed it. Keep unplanted trajectory prerequisites in the outline or arc plan, not as `OPEN` clues with invented `Introduced` chapters. Create an F### entry only when actual controlling prose establishes the clue, respecting provisional versus locked evidence. An existing clue's intended use may point to a planned character outcome, but the plan does not prove planting, development, or payoff; many behavioral and relational preparations need no F### at all.

## Current-state snapshot

Keep this short enough to load before every continuation. Record the exact end state: date and time, locations, active factual commitments, injuries, relationship status, available money and capacity, held evidence, secrets by knower, active threats, open orders or promises, and forbidden contradictions.

Do not turn planned emotional movement or possible scenes into factual current state.

## Narrative constitution and poetics router

`09-narrative-contract.md` is required for every project. It remains analysis and approval state, not factual canon. It must carry both the familiar story contract and a compact narrative constitution that tells later roles which aesthetic tests apply. Record `Status: APPROVED` and `Approved on: YYYY-MM-DD` only after author approval; `PROPOSED` and `RECALIBRATION-REQUIRED` block drafting and promotion. Every required field must contain a concrete value rather than a blank, `TBD`, or template placeholder.

`templates/narrative-contract.md` is the sole field schema and ordering for this file. This reference defines field meaning and validation policy only; do not reconstruct a second contract shape from prose here.

Do not force one named architecture, one causal regime, one character mode, one thematic debate, one attraction mode, or one moral proposition. The constitution should explain the project's own operating logic in the fewest fields needed. Record the approved engine as the single verdict `VIABLE` plus separate, substantive evidence and counterevidence-or-falsifier fields; a choice list, pending-evidence phrase, or unevidenced verdict blocks continuation. Attraction may come from care, curiosity, progression, relationship, justice, discovery, comedy, satire, tragic approach, social or intellectual participation, language, atmosphere, or another project-specific experience; do not reduce it to hooks. When thematic debate is active, use a question and competing answers rather than one compulsory moral. When thematic debate or ethical remainder is inactive, record `None—not active under the approved constitution — <reason>`. Reader return itself cannot be inactive, but its active scale may be larger than one chapter. Record when authorial commentary, coincidence, stable characters, quiet scenes, deliberate repetition, or unresolved endings are intentional and what effect should justify them.

For migration or recalibration, explicitly distinguish observed inherited practice from approved target poetics. Within the template's evidence, attention-risk, review-routing, preserve, and avoid fields, record: what the approved prose currently tends to do; which strengths remain protected; which recurrent patterns are known limitations rather than project identity; and what forward change is proposed. Authority remains exclusively in `00-project-rules.md`: the contract's two direction fields must mirror the exact `current_direction_scope` and `current_direction_approved_on` values and never grant authority. Frequency in earlier approved prose is evidence of the current pattern, not automatic authority to preserve it. Do not retroactively reinterpret or reopen locked prose.

The compact narrator-attention-silence block is always present in `09`. Create the expanded module from `templates/narrator-attention-silence.md` only when framing, focalization, distance, commentary rights, or strategic omission is complex enough to require separate tracking.

Use `templates/narrative-contract.md` for initialization or migration. Revise `09` only through recalibration, explicit approval, or evidence from approved chapters; provisional evidence may support a proposal but cannot silently redefine the approved constitution.

## Optional-module registry and activation

Keep every canonical module row from `templates/narrative-contract.md` in `09` and record `ACTIVE`, `INACTIVE`, or `DEFERRED`, with a short reason, evidence basis, artifact path when active, and review trigger or cadence. For `ACTIVE`, give the real cadence; for `INACTIVE`, give the evidence that would trigger reconsideration; for `DEFERRED`, give the next decision point. No row may remain blank. Do not create empty files for inactive modules. The template's exact module names are the registry identifiers; headings or artifact filenames do not create aliases.

- **Narrator-attention-silence expansion:** activate for multiple narrators, framed testimony, purposeful unreliability, variable distance, substantial authorial commentary, non-obvious compression, or strategic omission. Otherwise keep the compact block in `09`.
- **Voice matrix:** activate for central or recurring speakers when dialogue logic, social register, relationship-specific speech, or interchangeability needs cross-character comparison. Keep ordinary character voice evidence in `02` when a separate matrix adds no value.
- **Social force field:** activate when institutions, class, kinship, money, profession, custom, ecology, or historical transition repeatedly cause choices and consequences. Do not disguise an ambient system as a human antagonist.
- **Persistent consequence ledger:** activate when important costs survive the chapter and several are simultaneously open, cross an arc boundary, or are likely to be accidentally reset. Otherwise record the cost in `10` and `11`.
- **Genre-promise ledger:** activate when the project carries several promise classes, promises may remain dormant across arcs, or payoff debt cannot be reviewed reliably from `09` through `11` alone.
- **Adaptive opposition state:** activate only for a person, faction, organization, or other agent that has independent goals, information, resources, learning, and adaptive counterplay. Do not activate it for weather, fate, ordinary uncertainty, or a static rule.
- **Repetition variation and semantic echo:** activate when repeated situations, objects, phrases, locations, rituals, or images intentionally change meaning across distant passages. Keep clues that require factual payoff in the foreshadowing tracker instead.
- **Life-source dossier:** activate when historical, regional, professional, procedural, class, bodily, or material credibility depends on research, observation, interviews, or author-provided memory beyond existing canon.

Copy only activated templates into `data/modules/`:

- `templates/narrator-attention-silence.md`
- `templates/voice-matrix.md`
- `templates/social-force-field.md`
- `templates/consequence-ledger.md`
- `templates/genre-promise-ledger.md`
- `templates/opposition-state.md`
- `templates/semantic-echo-ledger.md`
- `templates/life-source-dossier.md`

Module activation is a routing decision, not a demand that its vocabulary appear in the manuscript.

## Arc ledger

Use stable IDs such as `A001`:

```markdown
## A001 — Arc name
- Planned range:
- Approval state and authority: `APPROVED — authority=USER — approved-on=YYYY-MM-DD` or `APPROVED — authority=DELEGATED-WITHIN-OUTLINE — approved-on=YYYY-MM-DD`; otherwise `PROPOSED | AUTHOR_DECISION_REQUIRED | RECALIBRATE`
- Route-comparison artifact and selected route:
- Central pressure, inertia, or cumulative condition:
- Character objectives:
- Present self-explanations, protected self-images or relationship masks, and incompatible desires or values when active:
- Active character modes and any intended movement, revelation, erosion, or steadfastness:
- Active opposition and counterplay:
- Active social or material forces, when applicable:
- Thematic test:
- Relationship movement:
- Genre promises advanced or paid:
- Reader-return hypothesis and current object of care, uncertainty, appetite, judgment, or immersion:
- Promised local payoff, deeper expectation renewed, and acceptable quiet or complete cadence:
- Strength-cost circuit; who gains, who bears the cost, its transmission and expected persistence:
- Promise-line causal coupling or approved parallel, relay, contrast, or other topology-specific relation:
- Canonical nine-part deep-solution signature:
- Comparison with the recent two or three comparable units:
- Escalation and persistent costs:
- Intended exit state:
- Remaining authorized flexibility inside the selected route:
- Forbidden deviations:
- Actual progress:
- Activated-module movements or references, when applicable:
- Evidence: `<project-relative-path>@<lowercase-64-sha256>; ...`
- Boundary audit required: YES | NO—unit not yet complete or before effective chapter
- Boundary audit evidence location: INLINE | `<already-required reviews/scale-report-path>@<lowercase-64-report-sha256>`
- Boundary audit exact range and chapter hashes:
- Boundary audit verdict: PASS | REVISE | AUTHOR_DECISION_REQUIRED | RECALIBRATE | PENDING
- Boundary audit canonical nine-part deep-solution signature:
- Boundary audit comparison with recent units:
- Boundary audit consequence and compensation state:
- Boundary audit enacted counterreading, when active:
- Boundary audit promise coupling under the declared topology:
- Boundary audit renewed reader-return evidence:
```

Do not require every chapter to complete an entire arc-shaped task. Apply the major-character trajectory guidance through existing values: connect `Character objectives` and `Active character modes and any intended movement, revelation, erosion, or steadfastness` to the relevant outline/profile direction and next prerequisite; use `Intended exit state` for this unit's contribution or justified deferral and `Remaining authorized flexibility inside the selected route` for unresolved execution. Reconcile achieved evidence and remaining gaps in `Actual progress`, using the existing boundary evidence location for the review. Keep field labels and approval grammar unchanged; no endpoint-completion quota, new report, or retrospective obligation is added.

For every structural unit containing a chapter at or after `narrative_execution_gate_effective_from`, bind the decision in one of two canonical forms. When a route artifact exists, its `Structural unit and approved scope` value uses exactly `A### | C###-C###`; the arc ID and chapter range must exactly equal that arc ledger entry's ID and `Planned range`:

- `briefs/A###-route-comparison.md — <exact selected-route value copied from the artifact>` when meaningful route freedom existed; the artifact and arc entry must record byte-identical approval state, authority, and date values in the exact grammar above;
- `NONE—no meaningful route freedom—<fixed higher-authority outcome and reason>` when the outline or prior author decision genuinely fixed the route.

Do not use the second form merely to avoid comparison. Every prospective arc entry must contain exactly one parseable `Planned range: C###-C###`, and every prospective chapter must be covered by a planned range before it can validate. Every `Evidence` item must use `<project-relative-path>@<lowercase-64-sha256>`, resolve inside the controlling project image, and match the exact file bytes; multiple items use exact `; ` separators. These are narrative and factual source bindings, not fabricated authority records. `USER` authority comes from the actual author interaction and is preserved with the exact approved artifact in version history.

`APPROVED — authority=DELEGATED-WITHIN-OUTLINE — approved-on=YYYY-MM-DD` is valid only when all of these conditions hold at once: project rules contain `direction_mode: delegated-within-outline`; `direction_delegation_scope` and `current_direction_scope` each contain exactly one parseable `C###-C###` range; each range independently contains the arc's complete `Planned range`; and the approval date is on or after both `direction_delegation_date` and `current_direction_approved_on`. Containment is inclusive. A named arc, prose description, partial overlap, delegation in another version, or either later authorization date cannot authorize the artifact. The route-comparison artifact and arc-ledger entry must copy the same complete approval value byte-for-byte. A date without one of the two exact authority forms, or any failed delegated condition, cannot authorize dependent work. Do not invent a self-referential hash of the route or arc artifact, or a mutable proxy, and pretend it is the author's approval.

For a structural unit whose completed range intersects `narrative_execution_gate_effective_from`, this arc entry is the sole canonical boundary verdict. Record `Boundary audit required: YES`, evidence location, the exact range and every current chapter hash, `PASS`, a completed `Actual progress` value rather than `NOT STARTED`, `IN PROGRESS`, `PENDING`, or `PROPOSED`, canonical deep-solution comparison, consequence state after insight or compensation, enacted thematic counterreading when active, topology-specific promise relation, and renewed reader-return evidence before seeking approval for the closing chapter or freeze. Use the exact hash grammar `C041-C044 | C041=<sha256>; C042=<sha256>; C043=<sha256>; C044=<sha256>`. A volume, freeze, or whole-work scale report may hold extended evidence, but the arc ledger must still carry the single authoritative verdict; never store competing verdicts. When `Boundary audit evidence location` is non-`INLINE`, it contains exactly one path@report-hash binding. The cited report must validate its scale, range, all covered chapter hashes, required dimensions, and `PASS` verdict. Missing, blank, stale, or non-passing fields block approval and promotion.

The conditional major-loss readiness-and-aftermath test is defined only in `references/reader-attraction.md`; it creates no new module, ledger, report, verdict, or schema field. When activated, the route comparison records its planning evidence through the existing object-of-care, forward-expectation, character-pressure, payoff-and-residue, cost-persistence, and protected-value fields; the selected arc plan carries it through reader return, character objectives, strength-cost, persistent costs, and intended exit; the boundary audit records the achieved result through consequence-and-compensation and renewed-reader-return evidence. If persistence is meant to mature later, record the next already-required audit point inside `Escalation and persistent costs` and then `Boundary audit consequence and compensation state`, rather than adding a field or forcing complete aftermath into the closing chapter. A plan, profile, page count, comic trait, severe event, or field completion is not proof that attachment or grief exists in the prose. When the test is inactive, do not add placeholder fields or retrofit older units.

## Narrative-pattern ledger

At and after `narrative_execution_gate_effective_from`, use one compact analysis entry per approved or controlling provisional chapter from `templates/narrative-pattern-ledger.md`; that template is the sole prospective field shape. Use it as well for every chapter in `current_workflow_adopted_chapters` and for every actually changed pre-gate chapter in a serial candidate's temporary pending-adoption set, so the current hash and report obligations remain identifiable before and after promotion. It stores only longitudinal signatures, carryover, comparison, and links to current reports, and must not repeat their detailed scene, voice, or reader-response diagnoses. Write a justified inactive value where allowed, `UNKNOWN — <missing evidence>` where evidence is absent, and never make reader return inactive. Use the canonical nine-part deep-solution signature in `narrative-design.md`. Never treat an interpretation here as higher authority than approved prose.

For locked chapters before a forward-migration gate, preserve an existing valid legacy entry. If none exists, add only this lightweight migration baseline: `Dominant pressure or dramatic question`, `Pattern signature`, `Evidence` naming the chapter, and `Status: ANALYSIS`. It supports longitudinal comparison without pretending that historical prose passed the current compact schema. Do not create current-style report links or nine-part fields for that legacy range. An existing compact-looking entry does not prove current-workflow adoption; only the waterline's persistent adopted set does.

From `narrative_execution_gate_effective_from`, every selected-route comparison, approved structural-unit plan, and compact narrative-pattern entry must use its canonical field shape and contain substantive evidence in each activated field, or the exact justified inactive form permitted by the constitution. The arc plan must carry an approved authority and date, source hashes, a governing pressure, inertia, or cumulative condition, reader return, payoff or cadence, topology-specific promise relation, canonical nine-part signature, recent comparison or an explicit first-unit baseline, intended exit, authorized flexibility, forbidden deviations, and actual progress. Blank character-pressure, promise-relation, cost-distribution, reader-return, or canonical deep-solution components cannot authorize dependent drafting, promotion, or freeze. Do not fill them with generic labels or repeat the field name as evidence.

Comparison follows the sole recurrence distinction in `narrative-design.md`, separating accidental plot repetition, deliberate transformation, and recognizable character or relationship continuity with specific present value. Keep the existing recurrence field labels; where transformation is not the intended effect, state that reason in the value instead of inventing a change. Different incidents, professions, places, or objects do not establish a different route when the canonical deep-solution signature remains unchanged. A scene may contribute through causality, revelation, atmosphere, social texture, rhythmic placement, or semantic echo; do not require all contributions at once.

Use these single ownership rules: `09` defines the stable project contract; a route-comparison artifact records alternatives and the selection decision; `10` records the selected structural-unit plan, progress, and canonical boundary verdict; the single execution brief records chapter expectations, the Writer handoff, and the input digest and is mandatory for every current-workflow, adopted, or serial pending-adoption chapter; current review reports record achieved effects; `11` records only compact cross-chapter signatures and evidence paths. Refer across files instead of copying full conclusions. The execution brief's approval line has exactly `APPROVED for C### within A### | C###-C###`; its chapter, arc, and range must equal the brief heading and the one approved arc-ledger range covering that chapter. It is part of the Writer-input digest and is not a substitute for the arc's dated approval authority.

In `provisional-manuscript`, the `Current draft index` has exactly six columns in the order shown by `templates/draft-state.md`. Its rows occur only beneath that heading, in ascending chapter order. An empty index contains only the header and separator; never leave the template's `C###` example as a row. Each real row independently binds the draft version/text hash, the computed Writer-input snapshot hash from its execution brief, working approval, accepted review set, and unresolved-proposal state. A placeholder row, five-column legacy interpretation, shifted index, misplaced or reordered row, malformed digest, or digest that differs from the execution brief is invalid.

Leave `Candidate freeze range and exact hashes` and `Boundary review required` present but empty while the provisional range remains a working checkpoint. A freeze is always a prefix of the current draft index and starts at its first row. Once prepared, every in-range draft row must use exactly `NONE—no unresolved proposal remains`, and `Promotion blockers` must use exactly `NONE—checked the frozen range and no promotion blocker remains`; contradictory suffixes are invalid. Use the exact `C###-C### | C###=<sha256>; ...` grammar over current draft files and the exact report pair `Boundary review required: continuity=<reviews/path>@<report-sha256> | narrative=<reviews/path>@<report-sha256>`. Both are existing scale-report types, not new verdict files. Each must be a real current file outside `reviews/history/`, with a matching report hash, `PASS`, the correct scale for `freeze_scope`, exact current chapter hashes, its complete required structure, and no unresolved blocker or author decision. The two reports must always have the same identity, scale, and report range. For `arc`, `volume`, and `explicit-range`, that report range equals the candidate freeze range. For `full-manuscript`, the candidate freeze field still names the current-draft prefix being promoted, while both `BOOK`/`WHOLE-BOOK` reports cover the complete current working manuscript from its first canonical chapter through the last current draft. A freeze report must not bind itself, the navigation, waterline, arc ledger, or `drafts/00-draft-state.md` as a supporting source.

## Migration compatibility

Treat this schema as additive:

1. Preserve all approved chapters, hashes, factual files, filenames, and the existing waterline.
2. For a legacy project with valid immutable `chapters/` and explicit prior chapter approvals, record `composition_mode: serial-canon`. Do not move those chapters into `drafts/`.
3. When prior approval semantics are unclear, mark composition mode `UNKNOWN` and ask before continuation; do not infer provisional promotion or canon demotion.
4. Expand the existing `09-narrative-contract.md` in place. Preserve its prior story promise, theme, genre promises, and evidence; add the constitution, routing, and module registry as analysis. Separate observed inherited strengths and limitations from approved target poetics, record known anti-patterns and falsifying evidence, and cite the exact forward-effective direction scope and date from `00-project-rules.md` without reopening locked prose or creating independent authority.
5. Add the attraction contract and evaluate the existing story engine from approved-text evidence. Record `reader_pull_review_basis: forward-migration` and set `reader_pull_review_effective_from` to the next unwritten chapter for locked projects, or the first current draft that will govern dependent work; do not require retrospective cold-reader reports unless the user authorizes an earlier start boundary and its approval date is recorded.
6. Record `narrative_execution_gate_basis: forward-migration` and its effective chapter at that same forward boundary. Earlier locked chapters may keep valid legacy report and pattern shapes; add only the lightweight four-field pattern baseline when an old entry is absent. Do not backfill strict blind blocks, nine-part signatures, compact prospective entries, route comparisons, or boundary audits unless the user explicitly authorizes an earlier start boundary and records its approval date.
7. Record the current `workflow_gate_baseline` in the archive waterline using the exact two-gate format above, matching the current rule gates exactly, and initialize `current_workflow_adopted_chapters: NONE`. Record `legacy_writer_input_v1_chapters: NONE`, or the exact sorted inventory of genuinely existing locked V1 briefs. Waterline advancement must not change the floor or V1 inventory. Only explicit author-approved retrospective authority may move a component earlier; update the current gate and matching baseline component together and preserve the prior state and approval evidence in version history. No component may move later.
8. When the pre-gate locked range is nonempty, run the sole `LEGACY-ROOT` shape from `references/review-gates.md` over exactly `C001` through `narrative_execution_gate_effective_from - 1`; record its path, exact SHA-256, through chapter, and `PASS`, with no audit-base waterline field. Run the first pass with `scripts/validate_project.py <project-root> --initialize-legacy-root`, write the exact `legacy_root_initial_validation` attestation only after that succeeds, then run ordinary validation without the flag. Later incremental reports each contain exactly one configured interval and continue from this root.
9. Create or update the one root `00_项目导航.md` to register existing official paths. Do not move, rename, merge, delete, or duplicate project files as an implied part of schema migration; prepare a separate inventory and obtain approval for any such organization work.
10. Treat absent optional artifacts as `INACTIVE` or `DEFERRED`, not corruption. Activate one only from manuscript evidence or a current project need.
11. Do not backfill unsupported character fields, social forces, symbols, or life details. Use `UNKNOWN`, and label retrospective narrative conclusions `ANALYSIS`.
12. A migration never changes approved prose or advances either canonical or provisional verification state.

## Platform profile

Create `12-platform-profile.md` only when the project targets a named platform. Record:

- platform and target reader;
- source links and `last_reviewed` date;
- update and length norms when verified;
- reader-return, hook, format, and content expectations;
- saturated patterns and differentiation opportunities;
- project-specific decisions adopted from the adapter;
- rejected recommendations and reasons;
- `status: ADVISORY`.

Do not copy platform observations from one novel into another without an explicit match.
