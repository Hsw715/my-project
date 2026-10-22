# C### execution brief

- Status and approval scope: APPROVED for C### within A### | C###-C###
- Chapter text target: <chapters/C###.md | drafts/C###.md>
- Approval-surface snapshot SHA-256: <lowercase-64-sha256 | NONE—no serial candidate approval snapshot>
- Writer-input snapshot SHA-256:

Replace every angle-bracket choice in the header with one bare value. Use the 64-character approval-surface hash only for a serial-candidate snapshot retained after promotion; otherwise use the exact `NONE—no serial candidate approval snapshot` sentinel.

## A. Fact guardrail — writer-visible

- Writer-authorized prose paths with exact hashes: <chapters/C###.md|drafts/C###.md|chapters/history/<replacement-id>/C###.md|drafts/history/<checkpoint>/C###.md>@<lowercase-64-sha256>; ... | NONE—no eligible prior prose>
- Structural unit and approved range: <A### | C###-C###>
- Opening state and relevant carryover:
- Controlling time facts and any comprehension need:
- Knowledge boundaries:
- Approved outcome, entry, and exit constraints:
- Fixed scene-order constraints, or `None—scene order remains flexible`:
- Relevant foreshadowing and persistent consequences:
- Inactive threads safe to defer, with factual reason:
- Forbidden contradictions and lock state:

## B. Editor-only narrative design record — do not pass wholesale to Writer

- Dominant chapter function and pressure:
- Participant stakes, tactics, and meaningful resistance:
- Expected versus actual effect; turn or cumulative contribution:
- Persistent cost, relationship movement, and reader-state movement:
- Payoff, recurrence, attention risk, and ending pressure:
- Optional scene possibilities and their compact value hypotheses:
- Withheld route rationale, thematic interpretation, later character understanding, and review expectations:

## C. Writer-facing execution subset — pass only this section with section A and A-listed prose

- Presently acknowledged aims, masks, means, and immediate pressure:
- Dominant chapter function:
- Scene-value priorities:
- Dominant reader-return contribution without design rationale:
- Authorized optional scene possibilities:
- Active narrator, time-display, tone, form, genre, platform, and aesthetic permissions:
- Locally inferable surface questions, with no final thematic answer or complete character diagnosis:
- Selected compact technique cards: `None—no additional technique needed`, or one to two cards separated by exact ` || `; each card contains exactly `Technique name | local function | eligibility evidence | minimum execution | prohibitions and authority boundary | non-duplication signal`, and no component may itself contain `|`:

## Persistence and handoff rule

Keep all field labels unchanged. Section C's `Presently acknowledged aims, masks, means, and immediate pressure` also carries relevant supported preferences, observable habitual conduct, and partner-specific responses under `references/narrative-design.md`'s character guidance. Present these as playable behavior, not a complete psychological explanation or a required emotional performance; self-awareness of an observed habit is not required. Put supporting factual constraints in A and authorize any supplied source prose there. Use the existing scene-value and reader-return fields for the live experience, without prescribing what a blind reader must answer. Do not attach a separate personality packet or pass the full character profile.

Keep the full major-character terminal direction and backward prerequisite chain in the existing editor-side planning records. Under B's existing withheld-rationale and expected-versus-actual fields, reference only the relevant direction and prerequisite rationale; do not duplicate the complete trajectory in each brief. A contains only relevant factual and binding current-outcome constraints; C translates needed present conditions into playable behavior without later outcomes or endgame explanations. When the endpoint is this chapter's approved event, pass that event in A normally. Preserve A/B/C isolation and every existing field label.

Apply `references/narrative-design.md`'s discovery rule without adding fields. In A, distinguish outcomes genuinely fixed by author or authorized-plan evidence from an editor's prediction; when none is fixed, state the remaining approved unit boundary instead of inventing a chapter result. In C, express the function, value and reader-return contribution as a playable working hypothesis unless higher authority fixes it. Optional scene possibilities are examples, not an exhaustive list of permitted actions. Keep formal/narrator permissions and A's commitments binding. After drafting, reconcile an authorized discovery in B and actual-progress records; never retroactively rewrite A/C to claim it was preplanned.

Keep one current brief per chapter. The full file belongs to the editor; the Writer receives only sections A and C plus the already-existing current or qualified-history prose whose path and exact hash appear in A. This field contains prose only; source provenance, canon ledgers, and other evidence used to derive A remain editor-side and confer no Writer read authority. Never authorize this chapter's not-yet-existing output target. In a serial candidate, a direct current-prose source must either match the same live-project path byte-for-byte or have a chapter number strictly earlier than the current target; later unapproved candidate prose is never Writer input. For a locked replacement whose old text is Writer input, first preserve the old bytes at the candidate's durable `chapters/history/<replacement-id>/C###.md` path and authorize that exact path/hash, not the candidate's rewritten current path. In a serial candidate, no other newly created history file is qualified: it must already exist byte-for-byte at the same live-project path, or be this exact live-old copy for a changed locked chapter inside the approved candidate scope. For a provisional rewrite that reads an earlier working-approved or reviewed draft, first preserve those exact bytes at `drafts/history/<checkpoint>/C###.md` and authorize that path/hash rather than the rewritten current draft target. No prose, canon file, or upstream artifact may be supplied through another channel. Do not create separate current fact-guardrail and drama-card files for the same chapter.

For every chapter at or after `narrative_execution_gate_effective_from`, every chapter named in `current_workflow_adopted_chapters`, and every chapter the Writer will create or rewrite inside a serial candidate, this persisted brief is required before Writer dispatch. The status line must name the heading's chapter and the one dated, approved arc-ledger range covering it; an unresolved or mismatched status blocks dispatch. A serial candidate copies the approval-surface digest from the second line of its live-base anchor. That 64-character value remains unchanged when the brief and reports are promoted into live canon; it is a historical input snapshot, not a demand that an old chapter match every later contract revision. A brief never created in a serial candidate uses the exact sentinel shown.

For every brief using the approval-surface field above, compute `Writer-input snapshot SHA-256` from this exact V2 payload encoded as UTF-8 with LF endings: ASCII domain prefix `WRITE-LONG-NOVEL-WRITER-INPUT-V2\n`; the chapter ID line `C###\n`; the target line `TARGET <exact Chapter text target value>\n`; the status line `STATUS <exact Status and approval scope value>\n`; the approval line `APPROVAL-SURFACE <exact Approval-surface snapshot SHA-256 value>\n`; the exact section-A bytes from its `## A.` heading up to but excluding the next H2 heading, including every trailing blank line; the exact byte separator `\n--WRITER-INPUT-C--\n`; then the exact section-C bytes from its `## C.` heading up to but excluding the next H2 heading, including every trailing blank line. Exclude the Writer-input hash line, section B, and this instruction section.

Store the three header values above without Markdown backticks; the angle brackets in this blank template are replacement notation, not literal bytes. An unchanged historical brief created before this V2 field existed remains valid under V1 only when its locked chapter appears in the waterline's one-time `legacy_writer_input_v1_chapters` inventory, and must not be backfilled: it has no `Approval-surface snapshot SHA-256` line and hashes `WRITE-LONG-NOVEL-WRITER-INPUT-V1\n`, `C###\n`, `TARGET <exact target>\n`, section A, the same separator, and section C. Deleting the V2 field never converts a brief to V1. V1 never authorizes a new or rewritten serial-candidate chapter or a provisional draft. Every path/hash pair in A must resolve inside the controlling project image and match the exact prose bytes, subject only to the promoted-draft surrogate defined in `references/project-schema.md`. A provisional brief promoted to canon retains its original `drafts/C###.md` target and V2 digest as historical dispatch evidence after that direct draft is retired; the matching current prose then exists at `chapters/C###.md`, and neither the brief nor its four reports is rehashed merely for this approved path promotion. Under V2, any other chapter ID, target, status, approval-surface snapshot, section-A byte, section-C byte, authorized-prose hash, or authorized-prose byte change creates a new Writer-input snapshot and invalidates all four reports; a section-B-only change does not. After output, actual pre-gate prose difference determines pending adoption; an unchanged legacy scope member does not. Do not backfill this brief for an unchanged legacy chapter before the gate that is neither adopted nor being rewritten.
