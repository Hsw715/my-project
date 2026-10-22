from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "validate_project.py"
SPEC = importlib.util.spec_from_file_location("validate_project", SCRIPT)
assert SPEC and SPEC.loader
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)


def deep_signature() -> str:
    return " | ".join(f"evidence-{index}" for index in range(1, 10))


def blind_report(
    *,
    chapter_id: str = "C001",
    text_hash: str = "1" * 64,
    writer_hash: str = "2" * 64,
    source_binding: str | None = None,
    owner: str = "PERSON",
    digest_override: str | None = None,
) -> bytes:
    block = "\n".join(
        (
            "- Object of care, fascination, worry, desire, judgment, or immersion: the estranged sisters",
            "- Specific forward question or desired experience: whether trust can survive disclosure",
            "- Credible uncertainty or openness: either sister may refuse the bargain",
            "- Local payoff, reframe, or protected experience: the accusation becomes a confession",
            "- Renewal beyond another task: reconciliation now threatens the family alliance",
            "- Attention drag and counterevidence: the inventory exchange briefly slows the scene",
            "- If the visible next task were completed without complication, what would still matter: which bond she chooses",
            f"- Continuation belongs primarily to: {owner}",
        )
    )
    digest = digest_override or hashlib.sha256(block.encode("utf-8")).hexdigest()
    source_binding = source_binding or f"chapters/{chapter_id}.md@{text_hash}"
    report = f"""# {chapter_id} cold reader-pull review
Verdict: SUFFICIENT_PULL
Text SHA-256: {text_hash}
Writer-input snapshot SHA-256: {writer_hash}

## Blind-pass sources

- Exact chapter and recent controlling prose: {source_binding}
- Withheld design and review artifacts: writer reasoning; drama card; route-selection rationale; complete character diagnosis; intended effect; attraction contract; advisory profile; prior review conclusions

## Spontaneous response

BLIND_BLOCK_BEGIN
{block}
BLIND_BLOCK_END

## Blind-pass integrity

- Blind-pass SHA-256: {digest}
- Blind block preserved byte-for-byte before contract consultation: YES
- Blind response returned and hashed before contract consultation: YES

## Project-route check after the blind pass

- Approved return sources consulted: relationship and ethical judgment
- Match or mismatch: match, with one local drag
- Quiet, complete-cadence, episodic, aesthetic, or other authorized route when applicable: not the active route
- Contract supplied no absent care object, desired experience, uncertainty, payoff, or upgraded task remainder: YES

## Evidence and routing

- Conclusion — exact text evidence — reader impact — minimum outcome-level correction: confession line — reverses blame — renews care — shorten inventory
- Material counterevidence: inventory exchange at the midpoint
- Cause scale: SCENE
- Return to: NONE
"""
    return report.encode("utf-8")


def route_candidate(number: int, name: str) -> str:
    movement = (
        "alliance breaks and a conditional truce begins"
        if number == 1
        else "the lie preserves the alliance while legal exposure begins"
    )
    return f"""## Route {number} — {name}
- Governing movement and exit state: {movement}
- Object of care and specific forward expectation: the sisters and their next choice
- Character desire and active pressure: protect the child while hiding the letter
- Present self-explanation, protected self-image or relationship mask, when active; otherwise `None—not active under the approved constitution — <evidence-based reason>`: she calls secrecy protection
- Credible uncertainty or openness: confession and concealment remain credible
- Incompatible desire or value; who gains, who bears the cost, and how long it persists, when active; otherwise `None—not active under the approved constitution — <evidence-based reason>`: the child gains safety while the sister bears distrust into the next unit
- Promise-line causal transmission under a braided topology, or the approved contrast, convergence, relay, parallel, or other relation: the family promise changes the legal choice
- Payoff, residue, and next-unit capacity: the letter is read but its author remains uncertain
- Difference from recent surface signature: confrontation replaces the prior evasive relay
- Deep-solution signature: {" | ".join(f"route-{number}-evidence-{index}" for index in range(1, 10))}
- Protected value and value sacrificed, when active; otherwise `None—not active under the approved constitution — <evidence-based reason>`: safety is protected and intimacy is sacrificed

"""


def route_artifact(source_binding: str) -> str:
    return f"""# A001 route comparison
- Structural unit and approved scope: A001 | C001-C003
- Sources and hashes: {source_binding}
- Attraction contract route: relationship care and ethical uncertainty
- Fixed outcomes and flexible decisions: disclosure occurs; its social route remains flexible

## Route candidates

{route_candidate(1, "Confession")}{route_candidate(2, "Protective lie")}## Route 3 — None—no third materially distinct route

## Decision
- Selected route or author decision required: Route 1 — Confession
- Why this route is strongest under the approved attraction contract: it converts care into an exposed choice
- Why rejected routes remain weaker or protect a different author-owned value: Route 2 preserves safety but postpones relational payment
- Story-engine verdict: VIABLE
- Approval state and authority: APPROVED — authority=USER — approved-on=2026-09-03
"""


def write_shared_candidate_arc_authority(
    live: Path,
    candidate: Path,
    *,
    planned_range: str = "C001-C002",
) -> None:
    text = f"""## A001 — Approved candidate arc
- Planned range: {planned_range}
- Approval state and authority: APPROVED — authority=USER — approved-on=2026-09-03
- Route-comparison artifact and selected route: NONE—no meaningful route freedom—fixed by the approved outline
- Actual progress: NOT STARTED
"""
    for project in (live, candidate):
        (project / "data" / "10-arc-ledger.md").write_text(
            text, encoding="utf-8"
        )


def audit_report(start: int, end: int, prior: int, previous_link: str) -> str:
    return f"""# Incremental continuity audit
Audit mode: INCREMENTAL
Prior audited waterline: C{prior:03d}
Range: C{start:03d}-C{end:03d}
Verdict: PASS

## Previous chain link
- Prior audit path, report SHA-256, through chapter, and verdict, or `None—first interval from C000`: {previous_link}

## Boundary context
- Preceding three to five chapters and hashes: boundary hashes verified

## Expanded earlier sources and open obligations
- Exact chapters, project entries, hashes, and reason each was reopened: all linked obligations checked

## Global state checks
- Manifest, waterline, factual ledgers, current state, foreshadowing, continuity decisions, numbering, and replacement history: all global state checked

## Findings
- Conclusion — exact evidence — impact — minimum correction: all checked facts agree — exact sources were checked — no conflict remains — None—checked exact evidence and no correction is required
"""


def arc_plan_section(source_binding: str) -> str:
    inactive = (
        "None—not active under the approved constitution — "
        "this unit does not activate that dimension"
    )
    return f"""## A001 — Test
- Approval state and authority: APPROVED — authority=USER — approved-on=2026-09-03
- Central pressure, inertia, or cumulative condition: disclosure threatens the sisters' remaining trust
- Character objectives: protect the child without surrendering the letter
- Present self-explanations, protected self-images or relationship masks, and incompatible desires or values when active: secrecy is still framed as protection
- Active character modes and any intended movement, revelation, erosion, or steadfastness: revelation through incompatible accounts
- Active opposition and counterplay: {inactive}
- Active social or material forces, when applicable: {inactive}
- Thematic test: care competes with the right to know
- Relationship movement: distrust becomes a conditional alliance
- Genre promises advanced or paid: the family mystery yields a verified name
- Reader-return hypothesis and current object of care, uncertainty, appetite, judgment, or immersion: whether the sisters can act together after disclosure
- Promised local payoff, deeper expectation renewed, and acceptable quiet or complete cadence: the letter is read and its authorship becomes the deeper question
- Strength-cost circuit; who gains, who bears the cost, its transmission and expected persistence: restraint protects the child while extending the sister's distrust
- Promise-line causal coupling or approved parallel, relay, contrast, or other topology-specific relation: the family disclosure changes the legal choice
- Canonical nine-part deep-solution signature: {deep_signature()}
- Comparison with the recent two or three comparable units: confession replaces evasion and shifts the cost bearer
- Escalation and persistent costs: distrust continues into the next unit
- Intended exit state: a conditional alliance with the author still unknown
- Remaining authorized flexibility inside the selected route: scene order remains flexible
- Forbidden deviations: do not reveal the author
- Actual progress: NOT STARTED — approved for drafting
- Activated-module movements or references, when applicable: {inactive}
- Evidence: {source_binding}
"""


def legacy_root_report(end: int, source_binding: str) -> str:
    return f"""# Legacy-root continuity audit
Audit mode: LEGACY-ROOT
Prior audited waterline: C000
Range: C001-C{end:03d}
Verdict: PASS

## Previous chain link
- Prior audit path, report SHA-256, through chapter, and verdict, or `None—first interval from C000`: None—first interval from C000

## Boundary context
- Preceding three to five chapters and hashes: C001 opening boundary verified from exact prose

## Expanded earlier sources and open obligations
- Exact chapters, project entries, hashes, and reason each was reopened: full prefix and every open obligation were checked

## Global state checks
- Manifest, waterline, factual ledgers, current state, foreshadowing, continuity decisions, numbering, and replacement history: all global state surfaces agree

## Findings
- Conclusion — exact evidence — impact — minimum correction: all checked facts agree — bound evidence agrees — no continuity conflict remains — None—checked exact evidence and no correction is required

## Sources, hashes, and verified range
- Verified range and coverage: C001-C{end:03d}
- Verified source bindings: {source_binding}

## Required dimensions
- Opening state, chronology, knowledge, inventory, promises, and replacement history
  - Conclusion: all required dimensions agree across C001-C{end:03d}
  - Exact chapter and project-file evidence: every listed source binding was checked
  - Impact at this scale: no continuity conflict remains in the verified prefix
  - Minimum correction: None—checked exact evidence and no correction is required

## Unresolved authority or source blockers
- Conclusion and exact evidence, or substantive confirmation that no blocker remains: None—checked the complete bound range and no unresolved authority or source blocker remains
"""


def create_legacy_root_sources(root: Path, end: int) -> str:
    chapters = root / "chapters"
    data = root / "data"
    manifest = root / "manifest"
    chapters.mkdir(parents=True, exist_ok=True)
    data.mkdir(parents=True, exist_ok=True)
    manifest.mkdir(parents=True, exist_ok=True)
    chapter_paths: list[Path] = []
    for number in range(1, end + 1):
        path = chapters / f"C{number:03d}.md"
        path.write_text(f"legacy chapter {number}\n", encoding="utf-8")
        chapter_paths.append(path)
    manifest_path = manifest / "chapter-hashes.sha256"
    manifest_path.write_text(
        "".join(
            f"{validator.sha256(path)}  chapters/{path.name}\n"
            for path in chapter_paths
        ),
        encoding="utf-8",
    )
    global_paths: list[Path] = []
    for name in validator.REQUIRED_DATA_FILES[:8]:
        path = data / name
        path.write_text(f"legacy control surface {name}\n", encoding="utf-8")
        global_paths.append(path)
    bound = [*chapter_paths, manifest_path, *global_paths]
    return "; ".join(
        f"{path.relative_to(root).as_posix()}@{validator.sha256(path)}"
        for path in bound
    )


def execution_brief_text(*, digest: str, editor_note: str = "private route rationale") -> str:
    return f"""# C001 execution brief

- Status and approval scope: APPROVED for C001 within A001 | C001-C002
- Chapter text target: chapters/C001.md
- Approval-surface snapshot SHA-256: NONE—no serial candidate approval snapshot
- Writer-input snapshot SHA-256: {digest}

## A. Fact guardrail — writer-visible

- Writer-authorized prose paths with exact hashes: NONE—no eligible prior prose
- Structural unit and approved range: A001 | C001-C002
- Opening state and relevant carryover: the sisters enter separately after the funeral
- Controlling time facts and any comprehension need: dawn on the first day, shown directly
- Knowledge boundaries: neither sister knows who wrote the letter
- Approved outcome, entry, and exit constraints: the letter is opened but authorship remains unknown
- Fixed scene-order constraints, or `None—scene order remains flexible`: None—scene order remains flexible
- Relevant foreshadowing and persistent consequences: the broken seal remains material evidence
- Inactive threads safe to defer, with factual reason: the estate dispute waits because no filing exists yet
- Forbidden contradictions and lock state: do not identify the letter's author

## B. Editor-only narrative design record — do not pass wholesale to Writer

- Dominant chapter function and pressure: {editor_note}

## C. Writer-facing execution subset — pass only this section with section A and A-listed prose

- Presently acknowledged aims, masks, means, and immediate pressure: each sister wants the letter without admitting fear
- Dominant chapter function: convert mutual suspicion into a conditional alliance
- Scene-value priorities: legibility, relational pressure, and a concrete partial payoff
- Dominant reader-return contribution without design rationale: care for the sisters under credible uncertainty
- Authorized optional scene possibilities: either sister may break the seal
- Active narrator, time-display, tone, form, genre, platform, and aesthetic permissions: close third, linear time, restrained family mystery
- Locally inferable surface questions, with no final thematic answer or complete character diagnosis: who sent the letter and which sister will trust first
- Selected compact technique cards: None—no additional technique needed

## Persistence and handoff rule

Editor-only persistence instructions.
"""


def core_report(
    kind: str,
    digest: str,
    *,
    chapter_id: str = "C001",
    source_path: str | None = None,
    writer_hash: str | None = None,
) -> str:
    source_path = source_path or f"chapters/{chapter_id}.md"
    writer_line = (
        f"Writer-input snapshot SHA-256: {writer_hash}\n"
        if writer_hash is not None
        else ""
    )
    header = (
        f"# {chapter_id} "
        + {
            "continuity": "continuity review",
            "narrative": "narrative review",
            "line-voice": "line-and-voice review",
        }[kind]
        + f"\nVerdict: PASS\nText SHA-256: {digest}\n{writer_line}\n"
    )
    source = f"- Source bindings: {source_path}@{digest}\n"
    checked = "None—checked exact bound evidence and no correction is required"
    four = (
        "- Conclusion: consistent with the bound text\n"
        "- Exact evidence: the cited chapter bytes establish this finding\n"
        "- Impact: no blocking effect remains\n"
        f"- Minimum correction: {checked}\n"
    )
    narrative_four = (
        "- Conclusion: consistent with the bound text\n"
        "- Exact text evidence: the cited chapter bytes establish this finding\n"
        "- Impact: no blocking effect remains\n"
        f"- Minimum correction: {checked}\n"
    )
    if kind == "continuity":
        dimensions = (
            "Opening state, time, and location",
            "Identity, relationships, and physical state",
            "Character knowledge",
            "Quantities, money, documents, objects, and access",
            "Consequences, promises, threats, and deadlines",
            "Foreshadowing, approved direction, and closing state",
        )
        body = "## Sources and hashes\n" + source + "\n"
        body += "".join(f"## {name}\n{four}\n" for name in dimensions)
        body += (
            "## Blockers, authority conflicts, and proposals\n"
            "- None—checked the bound sources and no authority conflict or blocker remains\n"
        )
        return header + body
    if kind == "narrative":
        body = "## Sources, constitution route, and comparison window\n" + source + "\n"
        body += "## Causality and scene value\n" + narrative_four + "- KEEP / COMPRESS / MERGE / CUT: KEEP\n\n"
        for name in (
            "Character mode, narrative weight, and ensemble topology",
            "Narrator authority, distance, and inference",
            "Social force and opposition pressure",
            "Persistent consequence and tragic causality",
            "Theme and genre promise",
        ):
            body += f"## {name}\n{narrative_four}\n"
        body += (
            "## Transformative recurrence, pacing, and ending\n"
            "- Conclusion: consistent with the bound text\n"
            "- Exact text evidence and comparison: the cited chapter and prior comparison support the finding\n"
            "- Impact: no blocking effect remains\n"
            f"- Minimum correction: {checked}\n"
        )
        return header + body
    finding = (
        "- Conclusion — evidence — impact — minimum correction: "
        "distinct — bound wording — voice remains legible — "
        "None—checked exact evidence and no correction is required\n"
    )
    return header + f"""## Sources and project-specific voice route
{source}
## Dialogue interchangeability
{finding}
## Explanation and inference
- Triple-explanation test: no redundant three-layer explanation in the bound text
- Abstract-commentary authorization: any abstraction remains narrator-authorized and specific
{finding}
## Language source and rhythm
- Generic-language test: phrasing remains specific to this scene and speaker
- Figurative, social, period, and narrator source: the bound text supports the chosen register
- Mechanical-pattern test: no untransformed mechanical pattern controls the passage
{finding}
## Narrator authority and ending residue
{finding}
## Intentional marked devices
- Authorized commentary, abstraction, refrain, repetition, stylization, or None: checked-none device use after reviewing the bound text
- Why it passes or fails in this context: the wording remains proportionate and nonredundant
"""


def write_live_base_anchor(candidate: Path, live_waterline: Path) -> Path:
    anchor = candidate / "staging" / "live-base-waterline.sha256"
    anchor.parent.mkdir(parents=True, exist_ok=True)
    live_root = live_waterline.parents[1]
    approval_surface = validator.candidate_approval_surface_sha256(live_root)
    assert approval_surface is not None
    anchor.write_text(
        f"{validator.sha256(live_waterline)}  data/08-archive-waterline.md\n"
        f"{approval_surface}  approval-surface\n",
        encoding="ascii",
    )
    return anchor


def create_provisional_cli_project(root: Path, *, defer_reviews: bool = True) -> None:
    """Create one controlling draft in an approved unfinished two-chapter unit."""
    for directory in (*validator.REQUIRED_DIRS, "drafts"):
        (root / directory).mkdir()
    for name in validator.REQUIRED_DATA_FILES:
        (root / "data" / name).write_text("project control facts\n", encoding="utf-8")
    rules_text = """source_mode: born-digital
composition_mode: provisional-manuscript
direction_mode: approve-each-arc
current_direction_scope: C001-C002
current_direction_approved_on: 2026-09-03
archive_mode: explicit-approval
authorized_draft_range: C001-C002
provisional_authorized_on: 2026-09-03
freeze_scope: arc
working_approval: continuity checked for the unfinished unit
working_review_cadence: structural-unit
reader_pull_review_effective_from: C001
reader_pull_review_basis: new-project
narrative_execution_gate_effective_from: C001
narrative_execution_gate_basis: new-project
"""
    (root / "data" / "00-project-rules.md").write_text(rules_text, encoding="utf-8")
    (root / "source" / "provenance.md").write_text("Originating brief: original sisters story\nRecorded on: 2026-09-03\nAuthority: user requested original work\n", encoding="utf-8")
    (root / "data" / "08-archive-waterline.md").write_text(
        "source_audit_status: NOT-APPLICABLE\nverified_through: C000\n"
        "current_workflow_adopted_chapters: NONE\n"
        "workflow_gate_baseline: reader-pull=new-project@C001 | narrative-execution=new-project@C001 | recorded-on=2026-09-03\n",
        encoding="utf-8",
    )
    contract_values = {key: "the sisters' distrust changes their next choice" for key, _ in validator.NARRATIVE_CONTRACT_FIELDS}
    contract_values.update(composition_authority="born-digital provisional-manuscript",
                           current_direction_scope="C001-C002", current_direction_approved_on="2026-09-03",
                           story_engine_verdict="VIABLE")
    contract_text = "Status: APPROVED\nApproved on: 2026-09-03\n" + "\n".join(
        f"{aliases[0]} {contract_values[key]}" for key, aliases in validator.NARRATIVE_CONTRACT_FIELDS
    ) + "\n"
    contract_text += "\n".join(f"| {name} | INACTIVE | not used in this unit | none | next unit |" for name in sorted(validator.EXPECTED_MODULES)) + "\n"
    contract = root / "data" / "09-narrative-contract.md"
    contract.write_text(contract_text, encoding="utf-8")
    arc = arc_plan_section(f"data/09-narrative-contract.md@{validator.sha256(contract)}")
    arc += "- Planned range: C001-C002\n- Route-comparison artifact and selected route: NONE—no meaningful route freedom—fixed by the approved author outline\n"
    (root / "data" / "10-arc-ledger.md").write_text(arc, encoding="utf-8")
    draft = root / "drafts" / "C001.md"
    draft.write_text("The sister held the seal without opening it.\n", encoding="utf-8")
    digest = validator.sha256(draft)
    (root / "manifest" / "chapter-hashes.sha256").write_text("", encoding="utf-8")
    (root / "manifest" / "draft-hashes.sha256").write_text(f"{digest}  drafts/C001.md\n", encoding="utf-8")
    brief = root / "briefs" / "C001-execution-brief.md"
    brief_text = execution_brief_text(digest="0" * 64).replace("chapters/C001.md", "drafts/C001.md")
    brief.write_text(brief_text, encoding="utf-8")
    _, writer_hash = validator.execution_brief_issues(root, chapter_number=1)
    assert writer_hash is not None
    brief.write_text(brief_text.replace("0" * 64, writer_hash), encoding="utf-8")
    (root / "reviews" / "C001-continuity.md").write_text(core_report("continuity", digest, source_path="drafts/C001.md", writer_hash=writer_hash), encoding="utf-8")
    if not defer_reviews:
        for kind in ("narrative", "line-voice"):
            (root / "reviews" / f"C001-{kind}.md").write_text(
                core_report(kind, digest, source_path="drafts/C001.md", writer_hash=writer_hash),
                encoding="utf-8",
            )
        (root / "reviews" / "C001-reader-pull.md").write_bytes(
            blind_report(text_hash=digest, writer_hash=writer_hash,
                         source_binding=f"drafts/C001.md@{digest}")
        )
    review_binding = (
        "continuity=PASS; narrative=DEFERRED; line-and-voice=DEFERRED; reader-pull=DEFERRED"
        if defer_reviews else
        "continuity=PASS; narrative=PASS; line-and-voice=PASS; reader-pull=SUFFICIENT_PULL"
    )
    (root / "data" / "11-narrative-pattern-ledger.md").write_text(f"""## C001 — Narrative analysis
- Constitution route and chapter function: protect the sisters' trust while testing secrecy
- Link from prior material and dominant continuity carrier: first chapter establishes the unopened letter
- Character-pressure signature: secrecy feels protective | reliable elder sister | holds the seal intact
- Surface narrative signature: disclosure threatens trust | the sisters face each other | hesitation exposes fear | the letter remains sealed | invites a choice
- Deep-solution signature: {deep_signature()}
- Reader-return signature: concern for the sisters | hesitation reveals fear | whether the seal will break | the inventory exchange briefly slows the scene
- Carryover and promise relation: suspicion remains | the sisters must decide together | intimacy complicates the family mystery
- Recurrence classification, transformed dimension, and recent counterevidence: first chapter establishes the comparison baseline
- Narrator or voice pattern only when longitudinally material; otherwise `None—not active under the approved constitution — <brief reason>`: None—not active under the approved constitution — first chapter has no longitudinal voice pattern
- Evidence and current review paths: drafts/C001.md@{digest}; reviews/C001-narrative.md; reviews/C001-line-voice.md; reviews/C001-reader-pull.md
- Status: ANALYSIS
""", encoding="utf-8")
    (root / "drafts" / "00-draft-state.md").write_text(f"""- Composition-mode authority: provisional-manuscript
- Canon base and canonical waterline: C000
- Current draft range: C001-C001
- Last reviewed draft snapshot SHA-256: {validator.draft_snapshot_sha256([(1, draft)])}
- Superseded-snapshot history location: drafts/history

## Current draft index

| Draft | Version and text hash | Writer-input snapshot SHA-256 | Working approval | Reviews tied to both hashes | Unresolved proposals |
|---|---|---|---|---|---|
| C001 | v1 {digest} | {writer_hash} | WORKING_APPROVED | {review_binding} | NONE—no unresolved proposal remains |

## Promotion state
- Candidate freeze range and exact hashes:
- Boundary review required:
""", encoding="utf-8")
    registry = [f"data/{name}" for name in validator.REQUIRED_DATA_FILES]
    registry += ["chapters/", "drafts/", "briefs/", "reviews/", "source/", "manifest/chapter-hashes.sha256", "manifest/draft-hashes.sha256"]
    navigation = "Project goal: explore the sisters' trust\nCurrent stage: drafting\nCurrent official version: working original\nLast updated: 2026-09-03\nCurrent main entry: drafts/00-draft-state.md\nNext task: finish the approved unit\n"
    navigation += "\n".join(f"| {path} | project control or prose | CURRENT | v1 | 2026-09-03 |" for path in registry) + "\n"
    (root / validator.NAVIGATION_FILENAME).write_text(navigation, encoding="utf-8")


class ValidatorUnitTests(unittest.TestCase):
    def test_working_checkpoint_only_defers_an_approved_open_draft_unit(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "data").mkdir()
            (root / "drafts").mkdir()
            arc_path = root / "data" / "10-arc-ledger.md"
            arc = (
                "## A001 — Working unit\n- Planned range: C001-C003\n"
                "- Approval state and authority: APPROVED — authority=USER — approved-on=2026-09-03\n"
            )
            arc_path.write_text(arc, encoding="utf-8")
            drafts = [(number, root / "drafts" / f"C{number:03d}.md") for number in (1, 2)]
            for number, path in drafts:
                path.write_text(f"draft {number}\n", encoding="utf-8")
            args = dict(
                rules_text="current_direction_scope: C001-C003\n",
                composition_mode="provisional-manuscript", cadence="structural-unit",
                chapters=[], drafts=drafts, authorized_draft_range=(1, 3),
            )
            self.assertEqual(validator.working_checkpoint_scope_issues(root, **args), ([], {1, 2}))
            closed = dict(args, drafts=drafts + [(3, root / "drafts" / "C003.md")])
            issues, eligible = validator.working_checkpoint_scope_issues(root, **closed)
            self.assertIn("working_checkpoint_requires_unfinished_structural_unit", issues)
            self.assertEqual(eligible, set())
            mixed = dict(args, chapters=[drafts[0]], drafts=drafts[1:])
            self.assertIn(
                "working_checkpoint_open_unit_must_be_draft_prefix",
                validator.working_checkpoint_scope_issues(root, **mixed)[0],
            )
            for change, expected in (
                ({"authorized_draft_range": (1, 2)}, "working_checkpoint_unit_outside_provisional_scope"),
                ({"rules_text": "current_direction_scope: C001-C002\n"}, "working_checkpoint_unit_outside_direction_scope"),
                ({"composition_mode": "serial-canon"}, "working_checkpoint_requires_provisional_manuscript"),
                ({"cadence": "chapter"}, "working_checkpoint_requires_structural_unit_cadence"),
                ({"candidate_requested": True}, "working_checkpoint_incompatible_validation_mode"),
                ({"promotion_ready": True}, "working_checkpoint_incompatible_validation_mode"),
                ({"initialize_legacy_root": True}, "working_checkpoint_incompatible_validation_mode"),
            ):
                with self.subTest(change=change):
                    issues, eligible = validator.working_checkpoint_scope_issues(root, **dict(args, **change))
                    self.assertIn(expected, issues)
                    self.assertEqual(eligible, set())
            state = root / "drafts" / "00-draft-state.md"
            state.write_text("- Candidate freeze range and exact hashes: C001-C002 | pending\n", encoding="utf-8")
            self.assertIn("working_checkpoint_forbidden_during_freeze", validator.working_checkpoint_scope_issues(root, **args)[0])
            state.unlink()
            arc_path.write_text(arc.replace("APPROVED — authority=USER", "PROPOSED — authority=USER"), encoding="utf-8")
            self.assertTrue(validator.working_checkpoint_scope_issues(root, **args)[0])

    def test_working_checkpoint_cannot_skip_or_overlap_prior_units(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "data").mkdir()
            ledger = root / "data" / "10-arc-ledger.md"
            authority = "- Approval state and authority: APPROVED — authority=USER — approved-on=2026-09-03\n"
            text = "## A001\n- Planned range: C001-C002\n" + authority
            text += "## A002\n- Planned range: C003-C005\n" + authority
            ledger.write_text(text, encoding="utf-8")
            args = dict(
                rules_text="current_direction_scope: C003-C005\n",
                composition_mode="provisional-manuscript", cadence="structural-unit",
                chapters=[], drafts=[(n, root / "drafts" / f"C{n:03d}.md") for n in (1, 2, 3)],
                authorized_draft_range=(1, 5),
            )
            self.assertEqual(validator.working_checkpoint_scope_issues(root, **args), ([], {3}))
            missing_prior = dict(args, drafts=[args["drafts"][0], args["drafts"][2]])
            self.assertIn("working_checkpoint_prior_unit_incomplete", validator.working_checkpoint_scope_issues(root, **missing_prior)[0])
            ledger.write_text(text.replace("C001-C002", "C001-C003"), encoding="utf-8")
            self.assertIn("working_checkpoint_frontier_unit_not_unique", validator.working_checkpoint_scope_issues(root, **args)[0])

    def test_deferred_draft_reviews_require_explicit_state_and_absent_reports(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for directory in ("data", "drafts", "briefs", "reviews", "chapters"):
                (root / directory).mkdir()
            (root / "data" / "10-arc-ledger.md").write_text(
                "## A001\n- Planned range: C001-C002\n"
                "- Approval state and authority: APPROVED — authority=USER — approved-on=2026-09-03\n",
                encoding="utf-8",
            )
            path = root / "drafts" / "C001.md"
            path.write_text("the unfinished unit opens\n", encoding="utf-8")
            digest = validator.sha256(path)
            brief = root / "briefs" / "C001-execution-brief.md"
            brief_text = execution_brief_text(digest="0" * 64).replace("chapters/C001.md", "drafts/C001.md")
            brief.write_text(brief_text, encoding="utf-8")
            _, writer_hash = validator.execution_brief_issues(root, chapter_number=1)
            assert writer_hash is not None
            brief.write_text(brief_text.replace("0" * 64, writer_hash), encoding="utf-8")
            row = ["C001", f"v1 {digest}", writer_hash, "WORKING_APPROVED",
                   "continuity=PASS; narrative=DEFERRED; line-and-voice=DEFERRED; reader-pull=DEFERRED",
                   "NONE—no unresolved proposal remains"]
            row_args = dict(number=1, path=path, row=row, reader_pull_effective_from=1)
            self.assertEqual(validator.provisional_draft_row_issues(root, **row_args, allow_deferred_reviews=True), [])
            self.assertIn("draft_reviews_not_bound_as_accepted:C001", validator.provisional_draft_row_issues(root, **row_args))
            continuity = root / "reviews" / "C001-continuity.md"
            continuity.write_text(core_report("continuity", digest, source_path="drafts/C001.md", writer_hash=writer_hash), encoding="utf-8")
            review_args = dict(core_review_effective_from=1, reader_pull_effective_from=1,
                               strict_reader_pull_from=1, writer_input_digests={1: writer_hash})
            self.assertEqual(validator.review_report_issues(root, [(1, path)], **review_args, deferred_review_numbers={1}), [])
            self.assertIn("missing_review:C001:narrative", validator.review_report_issues(root, [(1, path)], **review_args))
            narrative = root / "reviews" / "C001-narrative.md"
            narrative.write_text(core_report("narrative", "f" * 64, source_path="drafts/C001.md", writer_hash=writer_hash), encoding="utf-8")
            stale = validator.review_report_issues(root, [(1, path)], **review_args, deferred_review_numbers={1})
            self.assertIn("deferred_review_report_present:C001:narrative", stale)
            self.assertIn("review_text_hash_mismatch:C001:narrative", stale)
            narrative.unlink()
            continuity.write_text(core_report("continuity", "f" * 64, source_path="drafts/C001.md", writer_hash=writer_hash), encoding="utf-8")
            self.assertIn("review_text_hash_mismatch:C001:continuity", validator.review_report_issues(root, [(1, path)], **review_args, deferred_review_numbers={1}))
            canon = root / "chapters" / "C001.md"
            canon.write_text("locked canon\n", encoding="utf-8")
            canonical = validator.review_report_issues(root, [(1, canon)], **review_args, deferred_review_numbers={1})
            self.assertIn("deferred_review_requires_current_draft:C001", canonical)
            self.assertIn("missing_review:C001:narrative", canonical)
            self.assertIn("missing_review:C001:line-voice", canonical)
            self.assertIn("missing_review:C001:reader-pull", canonical)

    def test_working_checkpoint_cli_and_cadence_errors_are_structured(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "data").mkdir()
            rules = root / "data" / "00-project-rules.md"
            for cadence, extra, expected in (
                ("chapter", [], "working_checkpoint_requires_provisional_manuscript"),
                ("weekly", [], "invalid_working_review_cadence"),
                ("chapter\nworking_review_cadence: structural-unit", [], "duplicate_project_rule_field:working_review_cadence"),
                ("structural-unit", ["--promotion-ready"], "working_checkpoint_incompatible_validation_mode"),
                ("structural-unit", ["--initialize-legacy-root"], "working_checkpoint_incompatible_validation_mode"),
            ):
                rules.write_text(f"composition_mode: serial-canon\nworking_review_cadence: {cadence}\n", encoding="utf-8")
                result = subprocess.run([sys.executable, str(SCRIPT), str(root), "--working-checkpoint", *extra], capture_output=True, text=True, check=False)
                report = json.loads(result.stdout)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(report["status"], "blocked")
                self.assertEqual(report["validation_mode"], "working-checkpoint")
                self.assertEqual(report["deferred_review_chapters"], [])
                self.assertIn(expected, report["blockers"])

    def test_completed_unit_cold_context_binds_every_current_chapter_and_survives_promotion(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for directory in ("data", "drafts", "chapters", "briefs", "reviews"):
                (root / directory).mkdir()
            ledger = root / "data" / "10-arc-ledger.md"
            plan = (
                "## A001\n- Planned range: C001-C003\n"
                "- Approval state and authority: APPROVED — authority=USER — approved-on=2026-09-03\n"
            )
            ledger.write_text(plan, encoding="utf-8")
            paths = []
            bindings = []
            for number in (1, 2, 3):
                path = root / "drafts" / f"C{number:03d}.md"
                path.write_text(f"unit scene {number}\n", encoding="utf-8")
                paths.append(path)
                bindings.append((path.relative_to(root).as_posix(), validator.sha256(path)))
            report = root / "reviews" / "C001-reader-pull.md"
            raw = blind_report(text_hash=bindings[0][1], source_binding="; ".join(f"{p}@{h}" for p, h in bindings))
            report.write_bytes(raw)
            self.assertEqual(validator.strict_reader_pull_report_issues(report, "C001", "SUFFICIENT_PULL", paths[0]), [])
            partial = blind_report(text_hash=bindings[0][1], source_binding="; ".join(f"{p}@{h}" for p, h in (bindings[0], bindings[2])))
            report.write_bytes(partial)
            self.assertIn("cold_prose_source_from_future:C001:drafts/C003.md", validator.strict_reader_pull_report_issues(report, "C001", "SUFFICIENT_PULL", paths[0]))
            report.write_bytes(raw)
            ledger.write_text(plan.replace("C001-C003", "C001-C004"), encoding="utf-8")
            self.assertIn("cold_prose_source_from_future:C001:drafts/C002.md", validator.strict_reader_pull_report_issues(report, "C001", "SUFFICIENT_PULL", paths[0]))
            ledger.write_text(plan.replace("APPROVED — authority=USER", "PROPOSED — authority=USER"), encoding="utf-8")
            self.assertIn("cold_prose_source_from_future:C001:drafts/C002.md", validator.strict_reader_pull_report_issues(report, "C001", "SUFFICIENT_PULL", paths[0]))
            ledger.write_text(plan, encoding="utf-8")
            for path in paths:
                (root / "briefs" / f"{path.stem}-execution-brief.md").write_text(f"- Chapter text target: drafts/{path.name}\n", encoding="utf-8")
                path.rename(root / "chapters" / path.name)
            # The project may later change cadence or start a different provisional range.
            (root / "data" / "00-project-rules.md").write_text("working_review_cadence: chapter\nauthorized_draft_range: C010-C012\n", encoding="utf-8")
            self.assertEqual(validator.strict_reader_pull_report_issues(report, "C001", "SUFFICIENT_PULL", root / "chapters" / "C001.md"), [])
            (root / "chapters" / "C003.md").write_text("changed after review\n", encoding="utf-8")
            self.assertIn("cold_prose_source_from_future:C001:drafts/C002.md", validator.strict_reader_pull_report_issues(report, "C001", "SUFFICIENT_PULL", root / "chapters" / "C001.md"))

    def test_full_cli_checkpoint_is_distinct_from_archive_pass_and_still_checks_hashes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            create_provisional_cli_project(root)
            draft = root / "drafts" / "C001.md"

            def run(*flags: str) -> dict:
                result = subprocess.run([sys.executable, "-B", str(SCRIPT), str(root), *flags], capture_output=True, text=True, check=False)
                self.assertNotEqual(result.returncode, 2, result.stderr)
                return json.loads(result.stdout)

            checkpoint = run("--working-checkpoint")
            self.assertEqual(checkpoint["blockers"], [])
            self.assertEqual(checkpoint["status"], "working_checkpoint_pass")
            self.assertEqual(checkpoint["validation_mode"], "working-checkpoint")
            self.assertEqual(checkpoint["deferred_review_chapters"], ["C001"])
            ledger = root / "data" / "11-narrative-pattern-ledger.md"
            valid_ledger = ledger.read_text(encoding="utf-8")
            ledger.write_text("# Narrative-pattern ledger\n", encoding="utf-8")
            missing = run("--working-checkpoint")
            self.assertEqual(missing["status"], "blocked")
            self.assertIn("missing_narrative_ledger_entry:C001", missing["blockers"])
            ledger.write_text(valid_ledger, encoding="utf-8")
            ordinary = run()
            self.assertEqual(ordinary["status"], "blocked")
            self.assertIn("missing_review:C001:narrative", ordinary["blockers"])
            draft.write_text("Changed prose without refreshing bindings.\n", encoding="utf-8")
            changed = run("--working-checkpoint")
            self.assertEqual(changed["status"], "blocked")
            self.assertIn("draft_hash_mismatch:drafts/C001.md", changed["blockers"])
            self.assertIn("review_text_hash_mismatch:C001:continuity", changed["blockers"])

    def test_full_cli_requires_current_draft_narrative_ledger_without_canon_facts(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            create_provisional_cli_project(root, defer_reviews=False)

            def run() -> dict:
                result = subprocess.run(
                    [sys.executable, "-B", str(SCRIPT), str(root)],
                    capture_output=True, text=True, check=False,
                )
                self.assertIn(result.returncode, (0, 1), result.stderr)
                return json.loads(result.stdout)

            accepted = run()
            self.assertEqual(accepted["blockers"], [])
            self.assertEqual(accepted["status"], "pass")
            self.assertEqual(validator.ledger_sections(root / "data" / "04-chapter-ledger.md"), {})
            ledger = root / "data" / "11-narrative-pattern-ledger.md"
            valid_ledger = ledger.read_text(encoding="utf-8")
            invalid_cases = (
                ("# Narrative-pattern ledger\n", "missing_narrative_ledger_entry:C001"),
                ("## C001 — Narrative analysis\n- Status: ANALYSIS\n",
                 "narrative_ledger_field_count_invalid:C001:constitution_function"),
                (valid_ledger.replace(deep_signature(), " | ".join(deep_signature().split(" | ")[:-1])),
                 "narrative_ledger_signature_invalid:C001:deep_solution_signature"),
                (valid_ledger.replace("- Evidence and current review paths: drafts/C001.md", "- Evidence and current review paths: drafts/C002.md").replace("reviews/C001-", "reviews/C002-"),
                 "narrative_ledger_evidence_mismatch:C001"),
                (valid_ledger.replace("; reviews/C001-reader-pull.md", ""),
                 "narrative_ledger_review_path_missing:C001:reviews/C001-reader-pull.md"),
            )
            for contents, expected in invalid_cases:
                with self.subTest(blocker=expected):
                    ledger.write_text(contents, encoding="utf-8")
                    rejected = run()
                    self.assertEqual(rejected["status"], "blocked")
                    self.assertIn(expected, rejected["blockers"])
                    self.assertNotIn("missing_factual_ledger_entry:C001", rejected["blockers"])
            ledger.write_text(valid_ledger, encoding="utf-8")
            self.assertEqual(run()["status"], "pass")

    def test_pass_reports_reject_unresolved_findings_without_rejecting_short_chinese(self) -> None:
        self.assertTrue(validator.substantive_review_field("时间一致"))
        self.assertTrue(
            validator.substantive_review_field(
                "The previous UNKNOWN marker is resolved by C004"
            )
        )
        self.assertFalse(
            validator.four_part_review_finding(
                "AUTHOR_DECISION_REQUIRED — exact evidence here — "
                "blocking impact here — no correction required"
            )
        )
        report = audit_report(
            11,
            20,
            10,
            "reviews/AUDIT-C001-C010-continuity.md — "
            + "0" * 64
            + " — C010 — PASS",
        ).replace(
            "all checked facts agree — exact sources were checked — "
            "no conflict remains — None—checked exact evidence and no correction is required",
            "AUTHOR_DECISION_REQUIRED — evidence remains pending — "
            "blocking impact — no correction required",
        )
        issues, _ = validator.continuity_report_structure_issues(
            report,
            expected_mode="INCREMENTAL",
            expected_prior=10,
            issue_prefix="test",
        )
        self.assertIn("test_findings_invalid", issues)

    def test_strict_blind_report_validates_exact_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "reviews").mkdir()
            (root / "chapters").mkdir()
            chapter = root / "chapters" / "C001.md"
            chapter.write_text("chapter under review\n", encoding="utf-8")
            text_hash = validator.sha256(chapter)
            path = root / "reviews" / "C001-reader-pull.md"
            path.write_bytes(blind_report(text_hash=text_hash))
            self.assertEqual(
                validator.strict_reader_pull_report_issues(
                    path, "C001", "SUFFICIENT_PULL", chapter
                ),
                [],
            )
            chapter.write_text("chapter under review.\n", encoding="utf-8")
            changed_issues = validator.strict_reader_pull_report_issues(
                path, "C001", "SUFFICIENT_PULL", chapter
            )
            self.assertTrue(
                any(
                    "evidence_hash_mismatch" in issue
                    or "reviewed_text_hash_mismatch" in issue
                    or "text_hash_mismatch" in issue
                    for issue in changed_issues
                )
            )
            changed_hash = validator.sha256(chapter)
            path.write_bytes(blind_report(text_hash=changed_hash))
            self.assertEqual(
                validator.strict_reader_pull_report_issues(
                    path, "C001", "SUFFICIENT_PULL", chapter
                ),
                [],
            )

    def test_strict_blind_report_rejects_digest_crlf_and_task_only_pull(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "reviews").mkdir()
            (root / "chapters").mkdir()
            chapter = root / "chapters" / "C001.md"
            chapter.write_text("chapter under review\n", encoding="utf-8")
            text_hash = validator.sha256(chapter)
            path = root / "reviews" / "C001-reader-pull.md"
            path.write_bytes(
                blind_report(text_hash=text_hash, digest_override="0" * 64)
            )
            issues = validator.strict_reader_pull_report_issues(
                path, "C001", "SUFFICIENT_PULL", chapter
            )
            self.assertIn("cold_blind_hash_mismatch:C001", issues)

            path.write_bytes(
                blind_report(text_hash=text_hash).replace(b"\n", b"\r\n")
            )
            issues = validator.strict_reader_pull_report_issues(
                path, "C001", "SUFFICIENT_PULL", chapter
            )
            self.assertIn("cold_report_non_lf_endings:C001", issues)

            path.write_bytes(
                blind_report(text_hash=text_hash, owner="UNFINISHED_PROCESS")
            )
            issues = validator.strict_reader_pull_report_issues(
                path, "C001", "SUFFICIENT_PULL", chapter
            )
            self.assertIn(
                "cold_accepted_verdict_relies_on_unfinished_process:C001", issues
            )

    def test_candidate_replacement_cannot_repackage_live_blind_block(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            live = Path(temporary)
            candidate = live / "staging" / "current-candidate"
            for project in (live, candidate):
                (project / "chapters").mkdir(parents=True, exist_ok=True)
                (project / "reviews").mkdir(parents=True, exist_ok=True)
            live_chapter = live / "chapters" / "C001.md"
            candidate_chapter = candidate / "chapters" / "C001.md"
            live_chapter.write_text("old chapter\n", encoding="utf-8")
            candidate_chapter.write_text("revised chapter\n", encoding="utf-8")
            (live / "reviews" / "C001-reader-pull.md").write_bytes(
                blind_report(text_hash=validator.sha256(live_chapter))
            )
            candidate_report = candidate / "reviews" / "C001-reader-pull.md"
            candidate_report.write_bytes(
                blind_report(text_hash=validator.sha256(candidate_chapter))
            )
            self.assertIn(
                "cold_candidate_reused_live_blind_block:C001",
                validator.strict_reader_pull_report_issues(
                    candidate_report,
                    "C001",
                    "SUFFICIENT_PULL",
                    candidate_chapter,
                    candidate_scope=(1, 1),
                    candidate_replacement_numbers={1},
                ),
            )
            (live / "reviews" / "C001-reader-pull.md").unlink()
            live_second = live / "chapters" / "C002.md"
            live_second.write_text("another old chapter\n", encoding="utf-8")
            (live / "reviews" / "C002-reader-pull.md").write_bytes(
                blind_report(
                    chapter_id="C002",
                    text_hash=validator.sha256(live_second),
                )
            )
            self.assertIn(
                "cold_candidate_reused_live_blind_block:C001",
                validator.strict_reader_pull_report_issues(
                    candidate_report,
                    "C001",
                    "SUFFICIENT_PULL",
                    candidate_chapter,
                    candidate_scope=(1, 1),
                    candidate_replacement_numbers={1},
                ),
            )

    def test_promoted_draft_bindings_resolve_to_byte_identical_canon(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for directory in ("chapters", "drafts", "briefs", "reviews"):
                (root / directory).mkdir()
            chapter = root / "chapters" / "C001.md"
            chapter.write_text("approved promoted prose\n", encoding="utf-8")
            digest = validator.sha256(chapter)
            (root / "briefs" / "C001-execution-brief.md").write_text(
                "# C001 execution brief\n"
                "- Chapter text target: drafts/C001.md\n",
                encoding="utf-8",
            )
            source_binding = f"drafts/C001.md@{digest}"
            self.assertEqual(
                validator.evidence_binding_issues(
                    root,
                    source_binding,
                    issue_prefix="promoted",
                ),
                [],
            )
            continuity = core_report(
                "continuity", digest, source_path="drafts/C001.md"
            )
            self.assertEqual(
                validator.chapter_review_structure_issues(
                    root,
                    continuity,
                    kind="continuity",
                    chapter_id="C001",
                    text_path=chapter,
                ),
                [],
            )
            cold = root / "reviews" / "C001-reader-pull.md"
            cold.write_bytes(
                blind_report(text_hash=digest, source_binding=source_binding)
            )
            self.assertEqual(
                validator.strict_reader_pull_report_issues(
                    cold, "C001", "SUFFICIENT_PULL", chapter
                ),
                [],
            )
            chapter.write_text("drifted canon\n", encoding="utf-8")
            self.assertIn(
                "promoted_evidence_not_found:drafts/C001.md",
                validator.evidence_binding_issues(
                    root,
                    source_binding,
                    issue_prefix="promoted",
                ),
            )
            chapter.write_text("approved promoted prose\n", encoding="utf-8")
            retired_name = root / "drafts" / "C001.md"
            retired_name.symlink_to("../chapters/C001.md")
            self.assertIn(
                "promoted_evidence_symlink_forbidden:drafts/C001.md",
                validator.evidence_binding_issues(
                    root,
                    source_binding,
                    issue_prefix="promoted",
                ),
            )

    def test_strict_blind_report_rejects_empty_effect_extra_line_and_phase_reordering(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "reviews").mkdir()
            (root / "chapters").mkdir()
            chapter = root / "chapters" / "C001.md"
            chapter.write_text("chapter under review\n", encoding="utf-8")
            text_hash = validator.sha256(chapter)
            path = root / "reviews" / "C001-reader-pull.md"
            empty_effect = blind_report(text_hash=text_hash).replace(
                b"the estranged sisters", b"None--absent in prose", 1
            )
            path.write_bytes(empty_effect)
            self.assertTrue(
                any(
                    issue.startswith("cold_blind_field_empty:C001:object_of_care")
                    for issue in validator.strict_reader_pull_report_issues(
                        path, "C001", "SUFFICIENT_PULL", chapter
                    )
                )
            )

            extra_line = blind_report(text_hash=text_hash).replace(
                b"BLIND_BLOCK_END",
                b"- Extra interpretation: not allowed\nBLIND_BLOCK_END",
                1,
            )
            path.write_bytes(extra_line)
            self.assertIn(
                "cold_blind_block_shape_invalid:C001",
                validator.strict_reader_pull_report_issues(
                    path, "C001", "SUFFICIENT_PULL", chapter
                ),
            )

            report = blind_report(text_hash=text_hash).decode("utf-8")
            phase_two_line = (
                "- Approved return sources consulted: relationship and ethical judgment\n"
            )
            reordered = report.replace(phase_two_line, "", 1).replace(
                "BLIND_BLOCK_BEGIN\n", phase_two_line + "BLIND_BLOCK_BEGIN\n", 1
            )
            path.write_text(reordered, encoding="utf-8")
            self.assertIn(
                "cold_phase_two_field_before_blind_block:C001",
                validator.strict_reader_pull_report_issues(
                    path, "C001", "SUFFICIENT_PULL", chapter
                ),
            )

            first = (
                "- Approved return sources consulted: relationship and ethical judgment\n"
            )
            second = "- Match or mismatch: match, with one local drag\n"
            reordered_post = report.replace(first + second, second + first, 1)
            path.write_text(reordered_post, encoding="utf-8")
            self.assertIn(
                "cold_post_phase_order_invalid:C001",
                validator.strict_reader_pull_report_issues(
                    path, "C001", "SUFFICIENT_PULL", chapter
                ),
            )

    def test_strict_blind_preblock_and_prose_bindings_are_closed(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "reviews").mkdir()
            (root / "chapters").mkdir()
            chapter = root / "chapters" / "C002.md"
            prior = root / "chapters" / "C001.md"
            chapter.write_text("current chapter\n", encoding="utf-8")
            prior.write_text("prior chapter\n", encoding="utf-8")
            text_hash = validator.sha256(chapter)
            bindings = (
                f"chapters/C002.md@{text_hash}; "
                f"chapters/C001.md@{validator.sha256(prior)}"
            )
            path = root / "reviews" / "C002-reader-pull.md"
            canonical = blind_report(
                chapter_id="C002",
                text_hash=text_hash,
                source_binding=bindings,
            )
            path.write_bytes(canonical)
            self.assertEqual(
                validator.strict_reader_pull_report_issues(
                    path, "C002", "SUFFICIENT_PULL", chapter
                ),
                [],
            )

            path.write_bytes(
                canonical.replace(
                    b"## Spontaneous response\n\n",
                    b"- Intended effect: forbidden leak\n\n## Spontaneous response\n\n",
                    1,
                )
            )
            self.assertIn(
                "cold_pre_block_schema_invalid:C002",
                validator.strict_reader_pull_report_issues(
                    path, "C002", "SUFFICIENT_PULL", chapter
                ),
            )

            illegal = canonical.replace(
                f"chapters/C002.md@{text_hash}".encode("ascii"),
                f"data/04-chapter-ledger.md@{text_hash}".encode("ascii"),
                1,
            )
            path.write_bytes(illegal)
            illegal_issues = validator.strict_reader_pull_report_issues(
                path, "C002", "SUFFICIENT_PULL", chapter
            )
            self.assertTrue(
                any("cold_prose_source_namespace_invalid" in issue for issue in illegal_issues)
            )
            self.assertIn("cold_current_chapter_binding_invalid:C002", illegal_issues)

            reordered = canonical.replace(
                bindings.encode("ascii"),
                (
                    f"chapters/C001.md@{validator.sha256(prior)}; "
                    f"chapters/C002.md@{text_hash}"
                ).encode("ascii"),
                1,
            )
            path.write_bytes(reordered)
            self.assertIn(
                "cold_current_chapter_binding_invalid:C002",
                validator.strict_reader_pull_report_issues(
                    path, "C002", "SUFFICIENT_PULL", chapter
                ),
            )

    def test_strict_blind_postblock_rejects_every_extra_insertion_zone(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "reviews").mkdir()
            (root / "chapters").mkdir()
            chapter = root / "chapters" / "C001.md"
            chapter.write_text("chapter under review\n", encoding="utf-8")
            text_hash = validator.sha256(chapter)
            canonical = blind_report(text_hash=text_hash)
            path = root / "reviews" / "C001-reader-pull.md"
            insertions = (
                canonical.replace(
                    b"BLIND_BLOCK_END\n\n## Blind-pass integrity",
                    b"BLIND_BLOCK_END\n- Core review conclusion: leaked\n\n"
                    b"## Blind-pass integrity",
                    1,
                ),
                canonical.replace(
                    b"- Match or mismatch: match, with one local drag\n",
                    b"- Match or mismatch: match, with one local drag\n"
                    b"> hidden core-review conclusion\n",
                    1,
                ),
                canonical.replace(
                    b"- Return to: NONE\n",
                    b"- Return to: NONE\n<!-- trailing hidden conclusion -->\n",
                    1,
                ),
            )
            for tampered in insertions:
                with self.subTest(tampered=tampered[-80:]):
                    path.write_bytes(tampered)
                    self.assertIn(
                        "cold_post_block_schema_invalid:C001",
                        validator.strict_reader_pull_report_issues(
                            path, "C001", "SUFFICIENT_PULL", chapter
                        ),
                    )

    def test_deep_signature_requires_nine_nonlabel_parts(self) -> None:
        self.assertTrue(
            validator.valid_pipe_signature(
                deep_signature(), validator.DEEP_SOLUTION_PARTS
            )
        )
        self.assertFalse(
            validator.valid_pipe_signature(
                " | ".join(f"evidence-{index}" for index in range(1, 9)),
                validator.DEEP_SOLUTION_PARTS,
            )
        )
        self.assertFalse(
            validator.valid_pipe_signature(
                " | ".join(validator.DEEP_SOLUTION_PARTS),
                validator.DEEP_SOLUTION_PARTS,
            )
        )

    def test_route_candidates_require_two_complete_distinct_shapes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "data" / "09-narrative-contract.md"
            source.parent.mkdir()
            source.write_text("approved narrative contract\n", encoding="utf-8")
            binding = f"data/09-narrative-contract.md@{validator.sha256(source)}"
            text = route_artifact(binding)
            self.assertEqual(
                validator.strict_route_candidate_issues(
                    root, text, "A001", (1, 3)
                ),
                [],
            )
            candidate = root / "candidate"
            (candidate / "data").mkdir(parents=True)
            (candidate / "data" / "09-narrative-contract.md").write_text(
                "candidate state advanced after route approval\n",
                encoding="utf-8",
            )
            self.assertEqual(
                validator.strict_route_candidate_issues(
                    candidate,
                    text,
                    "A001",
                    (1, 3),
                    evidence_root=root,
                ),
                [],
            )
            broken = text.replace(
                "- Incompatible desire or value; who gains, who bears the cost, and how long it persists, when active; otherwise `None—not active under the approved constitution — <evidence-based reason>`: the child gains safety while the sister bears distrust into the next unit\n",
                "",
                1,
            )
            self.assertTrue(
                any(
                    "cost_persistence" in issue
                    for issue in validator.strict_route_candidate_issues(
                        root, broken, "A001", (1, 3)
                    )
                )
            )
            duplicate = text.replace(
                route_candidate(2, "Protective lie"),
                route_candidate(1, "Confession").replace(
                    "## Route 1 — Confession", "## Route 2 — Protective lie"
                ),
            )
            self.assertIn(
                "arc_route_candidates_not_distinct:A001:Route1,Route2",
                validator.strict_route_candidate_issues(
                    root, duplicate, "A001", (1, 3)
                ),
            )
            route_one_signature = " | ".join(
                f"route-1-evidence-{index}" for index in range(1, 10)
            )
            route_two_signature = " | ".join(
                f"route-2-evidence-{index}" for index in range(1, 10)
            )
            same_deep_solution = text.replace(
                route_two_signature, route_one_signature
            )
            self.assertIn(
                "arc_route_deep_solutions_not_distinct:A001:Route1,Route2",
                validator.strict_route_candidate_issues(
                    root, same_deep_solution, "A001", (1, 3)
                ),
            )
            unoffered = text.replace(
                "Selected route or author decision required: Route 1 — Confession",
                "Selected route or author decision required: Route 99 — Uncompared route",
            )
            self.assertIn(
                "arc_route_artifact_selection_invalid:A001",
                validator.strict_route_candidate_issues(
                    root, unoffered, "A001", (1, 3)
                ),
            )
            wrong_name = text.replace(
                "Selected route or author decision required: Route 1 — Confession",
                "Selected route or author decision required: Route 1 — Confession later",
            )
            self.assertIn(
                "arc_route_artifact_selection_not_candidate:A001",
                validator.strict_route_candidate_issues(
                    root, wrong_name, "A001", (1, 3)
                ),
            )
            (root / "briefs").mkdir()
            parallel = root / "briefs" / "A001-route-comparison-v2.md"
            parallel.write_text("parallel route\n", encoding="utf-8")
            self.assertIn(
                "parallel_current_route_artifact:A001:A001-route-comparison-v2.md",
                validator.strict_route_candidate_issues(
                    root, text, "A001", (1, 3)
                ),
            )
            parallel.unlink()
            wrong_hash = text.replace(validator.sha256(source), "0" * 64)
            self.assertTrue(
                any(
                    "evidence_hash_mismatch" in issue
                    for issue in validator.strict_route_candidate_issues(
                        root, wrong_hash, "A001", (1, 3)
                    )
                )
            )
            wrong_scope = text.replace("A001 | C001-C003", "A001 | C001-C004")
            self.assertIn(
                "arc_route_artifact_scope_mismatch:A001",
                validator.strict_route_candidate_issues(
                    root, wrong_scope, "A001", (1, 3)
                ),
            )

    def test_strict_arc_plan_requires_approved_substantive_hashed_plan(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "data" / "09-narrative-contract.md"
            source.parent.mkdir()
            source.write_text("approved narrative contract\n", encoding="utf-8")
            binding = f"data/09-narrative-contract.md@{validator.sha256(source)}"
            section = arc_plan_section(binding)
            self.assertEqual(
                validator.strict_arc_plan_issues(root, section, "A001"), []
            )
            broken = section.replace(
                "whether the sisters can act together after disclosure",
                "None—not active under the approved constitution — no reader return",
            ).replace(validator.sha256(source), "0" * 64)
            issues = validator.strict_arc_plan_issues(root, broken, "A001")
            self.assertIn("arc_plan_field_empty:A001:reader_return", issues)
            self.assertTrue(any("evidence_hash_mismatch" in issue for issue in issues))

            date_only = section.replace(
                "APPROVED — authority=USER — approved-on=2026-09-03",
                "APPROVED — 2026-09-03",
            )
            self.assertIn(
                "arc_plan_approval_authority_invalid:A001",
                validator.strict_arc_plan_issues(root, date_only, "A001"),
            )
            missing = section.replace(
                binding, f"data/missing.md@{'0' * 64}"
            )
            self.assertTrue(
                any(
                    "evidence_not_found" in issue
                    for issue in validator.strict_arc_plan_issues(
                        root, missing, "A001"
                    )
                )
            )

    def test_completed_boundary_binds_exact_range_and_hashes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            paths: dict[int, Path] = {}
            for number in (1, 2):
                path = root / f"C{number:03d}.md"
                path.write_text(f"chapter {number}\n", encoding="utf-8")
                paths[number] = path
            bound = "; ".join(
                f"C{number:03d}={validator.sha256(paths[number])}"
                for number in (1, 2)
            )
            section = f"""## A001 — Test
- Actual progress: COMPLETED — boundary audited
- Boundary audit required: YES
- Boundary audit evidence location: INLINE
- Boundary audit exact range and chapter hashes: C001-C002 | {bound}
- Boundary audit verdict: PASS
- Boundary audit canonical nine-part deep-solution signature: {deep_signature()}
- Boundary audit comparison with recent units: the cost bearer and decisive strategy both changed
- Boundary audit consequence and compensation state: distrust persists after the partial reward
- Boundary audit enacted counterreading, when active: None—not active under the approved constitution — this unit is non-thematic
- Boundary audit promise coupling under the declared topology: relationship loss changes the legal promise
- Boundary audit renewed reader-return evidence: the sisters remain the object of care
"""
            self.assertEqual(
                validator.boundary_arc_issues(
                    root,
                    arc_id="A001",
                    section=section,
                    planned_range=(1, 2),
                    working_paths=paths,
                ),
                [],
            )
            broken = section.replace(validator.sha256(paths[2]), "0" * 64)
            self.assertIn(
                "arc_boundary_hash_mismatch:A001:C002",
                validator.boundary_arc_issues(
                    root,
                    arc_id="A001",
                    section=broken,
                    planned_range=(1, 2),
                    working_paths=paths,
                ),
            )

            reviews = root / "reviews"
            reviews.mkdir()
            scale = reviews / "A001-narrative-audit.md"
            scale.write_text(
                f"""# A001 narrative audit
Scale: STRUCTURAL_UNIT
Range: C001-C002
Verdict: PASS

## Sources and constitution route
- Verified range and chapter hashes: C001-C002 | {bound}

## Required dimensions
- movement and consequence at the structural-unit boundary
  - Conclusion: the unit reaches its approved relational exit
  - Exact chapter and text evidence, including counterevidence: both bound chapters and the resisted disclosure support the finding
  - Impact at this scale: the consequence remains active beyond the local payoff
  - Minimum correction: None—checked exact evidence and no correction is required

## Open design or author decisions
- None—checked the approved route and no open author decision remains
""",
                encoding="utf-8",
            )
            external = section.replace(
                "Boundary audit evidence location: INLINE",
                "Boundary audit evidence location: "
                f"reviews/A001-narrative-audit.md@{validator.sha256(scale)}",
            )
            self.assertEqual(
                validator.boundary_arc_issues(
                    root,
                    arc_id="A001",
                    section=external,
                    planned_range=(1, 2),
                    working_paths=paths,
                ),
                [],
            )
            misplaced_header = scale.read_text(encoding="utf-8").replace(
                "Scale: STRUCTURAL_UNIT\nRange: C001-C002\nVerdict: PASS\n\n",
                "",
            ).replace(
                "## Sources and constitution route\n",
                "## Sources and constitution route\n"
                "Scale: STRUCTURAL_UNIT\nRange: C001-C002\nVerdict: PASS\n",
            )
            scale.write_text(misplaced_header, encoding="utf-8")
            misplaced_binding = re.sub(
                r"reviews/A001-narrative-audit\.md@[0-9a-f]{64}",
                f"reviews/A001-narrative-audit.md@{validator.sha256(scale)}",
                external,
            )
            self.assertIn(
                "arc_boundary_scale_report:A001_header_schema_invalid",
                validator.boundary_arc_issues(
                    root,
                    arc_id="A001",
                    section=misplaced_binding,
                    planned_range=(1, 2),
                    working_paths=paths,
                ),
            )
            scale.write_text(
                misplaced_header.replace(
                    "## Sources and constitution route\n"
                    "Scale: STRUCTURAL_UNIT\nRange: C001-C002\nVerdict: PASS\n",
                    "Scale: STRUCTURAL_UNIT\nRange: C001-C002\nVerdict: PASS\n\n"
                    "## Sources and constitution route\n",
                ),
                encoding="utf-8",
            )
            stale_binding = external.replace(validator.sha256(scale), "0" * 64)
            self.assertTrue(
                any(
                    "evidence_hash_mismatch" in issue
                    for issue in validator.boundary_arc_issues(
                        root,
                        arc_id="A001",
                        section=stale_binding,
                        planned_range=(1, 2),
                        working_paths=paths,
                    )
                )
            )
            supporting = scale.read_text(encoding="utf-8").replace(
                "## Required dimensions",
                "- Supporting source bindings, when needed: "
                f"data/missing.md@{'0' * 64}\n\n## Required dimensions",
            )
            scale.write_text(supporting, encoding="utf-8")
            supporting_binding = re.sub(
                r"reviews/A001-narrative-audit\.md@[0-9a-f]{64}",
                f"reviews/A001-narrative-audit.md@{validator.sha256(scale)}",
                external,
            )
            self.assertTrue(
                any(
                    "supporting_sources_evidence_not_found:data/missing.md" in issue
                    for issue in validator.boundary_arc_issues(
                        root,
                        arc_id="A001",
                        section=supporting_binding,
                        planned_range=(1, 2),
                        working_paths=paths,
                    )
                )
            )
            scale.write_text(
                supporting.replace(
                    "- Supporting source bindings, when needed: "
                    f"data/missing.md@{'0' * 64}\n\n",
                    "",
                ),
                encoding="utf-8",
            )
            scale.write_text(
                scale.read_text(encoding="utf-8").replace(
                    validator.sha256(paths[2]), "0" * 64
                ),
                encoding="utf-8",
            )
            wrong_chapter_hash = re.sub(
                r"reviews/A001-narrative-audit\.md@[0-9a-f]{64}",
                f"reviews/A001-narrative-audit.md@{validator.sha256(scale)}",
                external,
            )
            self.assertIn(
                "arc_boundary_scale_report:A001_chapter_hash_mismatch:C002",
                validator.boundary_arc_issues(
                    root,
                    arc_id="A001",
                    section=wrong_chapter_hash,
                    planned_range=(1, 2),
                    working_paths=paths,
                ),
            )

    def test_navigation_is_unique_and_complete(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "data").mkdir()
            (root / "source").mkdir()
            (root / "chapters").mkdir()
            (root / "manifest").mkdir()
            (root / "reviews").mkdir()
            for name in validator.REQUIRED_DATA_FILES:
                (root / "data" / name).write_text("x\n", encoding="utf-8")
            (root / "source" / "provenance.md").write_text("x\n", encoding="utf-8")
            (root / "manifest" / "chapter-hashes.sha256").write_text("", encoding="utf-8")
            rows = [
                (f"data/{name}", "official data")
                for name in validator.REQUIRED_DATA_FILES
            ] + [
                ("source/provenance.md", "origin"),
                ("chapters/", "canon collection"),
                ("manifest/chapter-hashes.sha256", "hashes"),
                ("reviews/", "current reviews"),
            ]
            table = "\n".join(
                f"| {path} | {purpose} | CURRENT | v1 | 2026-09-03 |"
                for path, purpose in rows
            )
            navigation = f"""# 00_项目导航
- 项目目标：complete the novel
- 当前阶段：drafting
- 当前正式版本：v1
- 最近更新时间：2026-09-03
- 当前主入口：data/06-current-state.md
- 下一步任务：draft C001

| 路径或受清单管理的文件组 | 用途 | 状态 | 当前版本或有效范围 | 最近更新时间 |
|---|---|---|---|---|
{table}
"""
            (root / validator.NAVIGATION_FILENAME).write_text(
                navigation, encoding="utf-8"
            )
            self.assertEqual(
                validator.navigation_issues(
                    root,
                    source_mode="born-digital",
                    composition_mode="serial-canon",
                    active_module_artifacts=set(),
                ),
                [],
            )
            (root / "项目导航-副本.md").write_text(navigation, encoding="utf-8")
            self.assertTrue(
                any(
                    issue.startswith("duplicate_or_parallel_project_navigation:")
                    for issue in validator.navigation_issues(
                        root,
                        source_mode="born-digital",
                        composition_mode="serial-canon",
                        active_module_artifacts=set(),
                    )
                )
            )

    def test_incremental_audit_chain_verifies_real_files_hashes_and_root(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            reviews = root / "reviews"
            reviews.mkdir()
            first = reviews / "AUDIT-C001-C010-continuity.md"
            first.write_text(
                audit_report(1, 10, 0, "None—first interval from C000"),
                encoding="utf-8",
            )
            first_link = (
                f"reviews/{first.name} — {validator.sha256(first)} — C010 — PASS"
            )
            second = reviews / "AUDIT-C011-C020-continuity.md"
            second.write_text(audit_report(11, 20, 10, first_link), encoding="utf-8")
            second_link = (
                f"reviews/{second.name} — {validator.sha256(second)} — C020 — PASS"
            )
            self.assertEqual(
                validator.continuity_audit_chain_issues(
                    root,
                    link_value=second_link,
                    expected_through=20,
                    interval=10,
                    allowed_legacy_root_through=None,
                ),
                [],
            )
            broken_link = second_link.replace(validator.sha256(second), "0" * 64)
            self.assertIn(
                f"continuity_audit_chain_report_hash_mismatch:reviews/{second.name}",
                validator.continuity_audit_chain_issues(
                    root,
                    link_value=broken_link,
                    expected_through=20,
                    interval=10,
                    allowed_legacy_root_through=None,
                ),
            )
            self.assertIn(
                "continuity_audit_chain_terminated_before_legacy_root",
                validator.continuity_audit_chain_issues(
                    root,
                    link_value=first_link,
                    expected_through=10,
                    interval=10,
                    allowed_legacy_root_through=44,
                ),
            )
            wrong_through = second_link.replace("C020 — PASS", "C999 — PASS")
            self.assertIn(
                "continuity_audit_chain_explicit_through_mismatch:expected_C020",
                validator.continuity_audit_chain_issues(
                    root,
                    link_value=wrong_through,
                    expected_through=20,
                    interval=10,
                    allowed_legacy_root_through=None,
                ),
            )

            second.write_bytes(b"\xff\xfe")
            invalid_utf8_link = (
                f"reviews/{second.name} — {validator.sha256(second)} — C020 — PASS"
            )
            self.assertIn(
                f"continuity_audit_chain_report_not_utf8:reviews/{second.name}",
                validator.continuity_audit_chain_issues(
                    root,
                    link_value=invalid_utf8_link,
                    expected_through=20,
                    interval=10,
                    allowed_legacy_root_through=None,
                ),
            )

    def test_migration_audit_root_sets_its_own_incremental_cadence(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            reviews = root / "reviews"
            reviews.mkdir()
            binding = create_legacy_root_sources(root, 44)
            report = reviews / "AUDIT-C001-C044-continuity.md"
            report.write_text(
                legacy_root_report(44, binding),
                encoding="utf-8",
            )
            waterline = f"""latest_required_continuity_audit: reviews/{report.name}
latest_required_continuity_audit_sha256: {validator.sha256(report)}
latest_required_continuity_audit_through: C044
latest_required_continuity_audit_verdict: PASS
legacy_root_initial_validation: reviews/{report.name}@{validator.sha256(report)} — verified-on=2026-09-03
"""
            issues, warnings = validator.latest_continuity_audit_issues(
                root,
                waterline_text=waterline,
                last_working_chapter=44,
                interval=10,
                narrative_execution_gate_effective_from=45,
            )
            self.assertEqual(issues, [])
            self.assertIn("legacy_full_prefix_audit_chain_root:C044", warnings)
            initial_without_attestation = "\n".join(
                line
                for line in waterline.splitlines()
                if not line.startswith("legacy_root_initial_validation:")
            )
            self.assertEqual(
                validator.latest_continuity_audit_issues(
                    root,
                    waterline_text=initial_without_attestation,
                    last_working_chapter=44,
                    interval=10,
                    narrative_execution_gate_effective_from=45,
                    initialize_legacy_root=True,
                )[0],
                [],
            )
            late_bootstrap, _ = validator.latest_continuity_audit_issues(
                root,
                waterline_text=initial_without_attestation,
                last_working_chapter=45,
                working_frontier=45,
                interval=10,
                narrative_execution_gate_effective_from=45,
                initialize_legacy_root=True,
            )
            self.assertIn(
                "legacy_root_initialization_not_at_canonical_boundary",
                late_bootstrap,
            )
            frontier_without_attestation, _ = (
                validator.latest_continuity_audit_issues(
                    root,
                    waterline_text=initial_without_attestation,
                    last_working_chapter=44,
                    working_frontier=45,
                    interval=10,
                    narrative_execution_gate_effective_from=45,
                )
            )
            self.assertIn(
                "legacy_root_initial_validation_invalid",
                frontier_without_attestation,
            )
            self.assertEqual(
                validator.latest_continuity_audit_issues(
                    root,
                    waterline_text=waterline,
                    last_working_chapter=44,
                    working_frontier=54,
                    interval=10,
                    narrative_execution_gate_effective_from=45,
                )[0],
                [],
            )
            # These are historical migration fingerprints after the frontier
            # advances; their current bytes must evolve without invalidating
            # the hash-linked root report.
            (root / "data" / "04-chapter-ledger.md").write_text(
                "ledger advanced for later chapters\n", encoding="utf-8"
            )
            with (root / "manifest" / "chapter-hashes.sha256").open(
                "a", encoding="utf-8"
            ) as manifest:
                for number in range(45, 55):
                    later = root / "chapters" / f"C{number:03d}.md"
                    later.write_text(
                        f"later chapter {number}\n", encoding="utf-8"
                    )
                    manifest.write(
                        f"{validator.sha256(later)}  chapters/C{number:03d}.md\n"
                    )
            overdue, _ = validator.latest_continuity_audit_issues(
                root,
                waterline_text=waterline,
                last_working_chapter=54,
                interval=10,
                narrative_execution_gate_effective_from=45,
            )
            self.assertIn(
                "required_continuity_audit_overdue:next_due_C054", overdue
            )
            self.assertFalse(
                any("verified_sources_evidence_hash_mismatch" in issue for issue in overdue)
            )
            no_initial_attestation = "\n".join(
                line
                for line in waterline.splitlines()
                if not line.startswith("legacy_root_initial_validation:")
            )
            unattested, _ = validator.latest_continuity_audit_issues(
                root,
                waterline_text=no_initial_attestation,
                last_working_chapter=54,
                interval=10,
                narrative_execution_gate_effective_from=45,
            )
            self.assertIn("legacy_root_initial_validation_invalid", unattested)

            legacy_twenty = root / "chapters" / "C020.md"
            old_twenty = legacy_twenty.read_bytes()
            old_twenty_hash = validator.sha256(legacy_twenty)
            replacement_history = (
                root / "chapters" / "history" / "replace-020" / "C020.md"
            )
            replacement_history.parent.mkdir(parents=True)
            replacement_history.write_bytes(old_twenty)
            legacy_twenty.write_text("approved replacement chapter 20\n", encoding="utf-8")
            replacement_waterline = waterline + (
                "approved_replacement: C020"
                f" | old={old_twenty_hash}"
                f" | new={validator.sha256(legacy_twenty)}"
                " | history=chapters/history/replace-020/C020.md"
                f"@{old_twenty_hash}"
                " | scope=C020-C020 | authority=USER"
                " | approved-on=2026-09-03\n"
            )
            (root / "data" / "08-archive-waterline.md").write_text(
                replacement_waterline, encoding="utf-8"
            )
            self.assertEqual(
                validator.latest_continuity_audit_issues(
                    root,
                    waterline_text=replacement_waterline,
                    last_working_chapter=44,
                    interval=10,
                    narrative_execution_gate_effective_from=45,
                )[0],
                [],
            )
            legacy_twenty.write_bytes(old_twenty)
            (root / "data" / "08-archive-waterline.md").write_text(
                waterline, encoding="utf-8"
            )

            root_link = (
                f"reviews/{report.name} — {validator.sha256(report)} — C044 — PASS"
            )
            incremental = reviews / "AUDIT-C045-C054-continuity.md"
            incremental.write_text(
                audit_report(45, 54, 44, root_link), encoding="utf-8"
            )
            current = f"""latest_required_continuity_audit: reviews/{incremental.name}
latest_required_continuity_audit_sha256: {validator.sha256(incremental)}
latest_required_continuity_audit_base: C044
latest_required_continuity_audit_through: C054
latest_required_continuity_audit_verdict: PASS
legacy_root_initial_validation: reviews/{report.name}@{validator.sha256(report)} — verified-on=2026-09-03
"""
            self.assertEqual(
                validator.latest_continuity_audit_issues(
                    root,
                    waterline_text=current,
                    last_working_chapter=54,
                    interval=10,
                    narrative_execution_gate_effective_from=45,
                ),
                ([], []),
            )

            duplicate_range = report.read_text(encoding="utf-8") + "Range: C001-C044\n"
            report.write_text(duplicate_range, encoding="utf-8")
            duplicate_waterline = waterline.replace(
                next(
                    line.split(": ", 1)[1]
                    for line in waterline.splitlines()
                    if line.startswith("latest_required_continuity_audit_sha256:")
                ),
                validator.sha256(report),
            )
            duplicate_issues, _ = validator.latest_continuity_audit_issues(
                root,
                waterline_text=duplicate_waterline,
                last_working_chapter=44,
                interval=10,
                narrative_execution_gate_effective_from=45,
            )
            self.assertIn(
                "required_continuity_audit_report_range_mismatch",
                duplicate_issues,
            )

    def test_legacy_root_requires_exact_range_order_and_complete_real_bindings(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            binding = create_legacy_root_sources(root, 3)
            report = legacy_root_report(3, binding)
            self.assertEqual(
                validator.legacy_root_scale_issues(
                    root,
                    report,
                    expected_end=3,
                    issue_prefix="legacy",
                ),
                [],
            )
            unresolved_dimension = report.replace(
                "all required dimensions agree across C001-C003",
                "AUTHOR_DECISION_REQUIRED — the source conflict remains",
            )
            self.assertIn(
                "legacy_required_dimensions_schema_invalid",
                validator.legacy_root_scale_issues(
                    root,
                    unresolved_dimension,
                    expected_end=3,
                    issue_prefix="legacy",
                ),
            )
            contradictory_clear = report.replace(
                "None—checked the complete bound range and no unresolved authority or source blocker remains",
                "None—checked the complete bound range and no unresolved authority or source blocker remains, but author must choose",
            )
            self.assertIn(
                "legacy_unresolved_blockers_schema_invalid",
                validator.legacy_root_scale_issues(
                    root,
                    contradictory_clear,
                    expected_end=3,
                    issue_prefix="legacy",
                ),
            )

            (root / "data" / "04-chapter-ledger.md").write_text(
                "later chapters changed this mutable ledger\n", encoding="utf-8"
            )
            frontier_issues = validator.legacy_root_scale_issues(
                root,
                report,
                expected_end=3,
                issue_prefix="legacy",
                verify_mutable_fingerprint=True,
            )
            self.assertTrue(
                any("data/04-chapter-ledger.md" in issue for issue in frontier_issues)
            )
            self.assertEqual(
                validator.legacy_root_scale_issues(
                    root,
                    report,
                    expected_end=3,
                    issue_prefix="legacy",
                    verify_mutable_fingerprint=False,
                ),
                [],
            )
            legacy_chapter = root / "chapters" / "C002.md"
            original_legacy_bytes = legacy_chapter.read_bytes()
            legacy_chapter.write_text("illegal legacy rewrite\n", encoding="utf-8")
            self.assertTrue(
                any(
                    "verified_legacy_chapters_evidence_hash_mismatch:chapters/C002.md"
                    in issue
                    for issue in validator.legacy_root_scale_issues(
                        root,
                        report,
                        expected_end=3,
                        issue_prefix="legacy",
                        verify_mutable_fingerprint=False,
                    )
                )
            )
            legacy_chapter.write_bytes(original_legacy_bytes)

            wrong_range = report.replace(
                "Verified range and coverage: C001-C003",
                "Verified range and coverage: C001-C002",
            )
            self.assertIn(
                "legacy_verified_range_mismatch",
                validator.legacy_root_scale_issues(
                    root, wrong_range, expected_end=3, issue_prefix="legacy"
                ),
            )

            missing_binding = re.sub(
                r"chapters/C002\.md@[0-9a-f]{64}; ", "", report, count=1
            )
            self.assertIn(
                "legacy_verified_sources_schema_invalid",
                validator.legacy_root_scale_issues(
                    root, missing_binding, expected_end=3, issue_prefix="legacy"
                ),
            )

            reordered = report.replace(
                "## Required dimensions", "## TEMP", 1
            ).replace(
                "## Unresolved authority or source blockers",
                "## Required dimensions",
                1,
            ).replace("## TEMP", "## Unresolved authority or source blockers", 1)
            reordered_issues = validator.legacy_root_scale_issues(
                root, reordered, expected_end=3, issue_prefix="legacy"
            )
            self.assertIn("legacy_heading_order_invalid", reordered_issues)

            (root / "chapters" / "C002.md").write_text(
                "drifted legacy chapter\n", encoding="utf-8"
            )
            self.assertTrue(
                any(
                    "evidence_hash_mismatch:chapters/C002.md" in issue
                    for issue in validator.legacy_root_scale_issues(
                        root, report, expected_end=3, issue_prefix="legacy"
                    )
                )
            )

    def test_continuity_root_due_before_first_interval_and_interval_zero_blocks(self) -> None:
        issues, _ = validator.latest_continuity_audit_issues(
            Path("."),
            waterline_text="",
            last_working_chapter=4,
            interval=10,
            narrative_execution_gate_effective_from=5,
        )
        self.assertIn(
            "missing_or_invalid_required_continuity_audit_through", issues
        )
        invalid, _ = validator.latest_continuity_audit_issues(
            Path("."),
            waterline_text="",
            last_working_chapter=0,
            interval=0,
            narrative_execution_gate_effective_from=1,
        )
        self.assertEqual(invalid, ["invalid_continuity_audit_interval"])
        without_root, _ = validator.latest_continuity_audit_issues(
            Path("."),
            waterline_text=(
                "legacy_root_initial_validation: "
                "reviews/AUDIT-C001-C001-continuity.md@"
                + "0" * 64
                + " — verified-on=2026-09-03\n"
            ),
            last_working_chapter=0,
            interval=10,
            narrative_execution_gate_effective_from=1,
        )
        self.assertIn("legacy_root_attestation_without_root", without_root)

    def test_candidate_legacy_root_accepts_only_actual_live_old_replacement(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            live = Path(temporary)
            candidate = live / "staging" / "current-candidate"
            binding = create_legacy_root_sources(candidate, 1)
            report = legacy_root_report(1, binding)
            live_chapter = live / "chapters" / "C001.md"
            live_chapter.parent.mkdir(parents=True)
            candidate_chapter = candidate / "chapters" / "C001.md"
            live_chapter.write_bytes(candidate_chapter.read_bytes())
            old_bytes = live_chapter.read_bytes()
            candidate_chapter.write_text("candidate replacement\n", encoding="utf-8")
            history = candidate / "chapters" / "history" / "r001" / "C001.md"
            history.parent.mkdir(parents=True)
            history.write_bytes(old_bytes)

            unqualified = validator.legacy_root_scale_issues(
                candidate,
                report,
                expected_end=1,
                issue_prefix="legacy_candidate",
                verify_mutable_fingerprint=False,
            )
            self.assertTrue(
                any(
                    "verified_legacy_chapters_evidence_hash_mismatch:chapters/C001.md"
                    in issue
                    for issue in unqualified
                )
            )
            self.assertEqual(
                validator.legacy_root_scale_issues(
                    candidate,
                    report,
                    expected_end=1,
                    issue_prefix="legacy_candidate",
                    verify_mutable_fingerprint=False,
                    candidate_replacement_numbers={1},
                ),
                [],
            )
            live_chapter.write_text("different live bytes\n", encoding="utf-8")
            stale = validator.legacy_root_scale_issues(
                candidate,
                report,
                expected_end=1,
                issue_prefix="legacy_candidate",
                verify_mutable_fingerprint=False,
                candidate_replacement_numbers={1},
            )
            self.assertTrue(
                any(
                    "verified_legacy_chapters_evidence_hash_mismatch:chapters/C001.md"
                    in issue
                    for issue in stale
                )
            )

    def test_forward_migration_gate_starts_at_first_controlling_draft(self) -> None:
        self.assertEqual(
            validator.validate_forward_gate(
                label="narrative_execution_gate",
                effective_from=42,
                basis="forward-migration",
                locked_numbers=list(range(1, 42)),
                draft_numbers=[42, 43],
            ),
            [],
        )
        self.assertTrue(
            validator.validate_forward_gate(
                label="narrative_execution_gate",
                effective_from=43,
                basis="forward-migration",
                locked_numbers=list(range(1, 42)),
                draft_numbers=[42, 43],
            )
        )

    def test_forward_migration_gate_remains_fixed_after_archive_advances(self) -> None:
        self.assertEqual(
            validator.validate_forward_gate(
                label="narrative_execution_gate",
                effective_from=41,
                basis="forward-migration",
                locked_numbers=list(range(1, 45)),
                draft_numbers=[],
            ),
            [],
        )

    def test_provisional_draft_state_uses_six_bound_columns(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "drafts").mkdir()
            (root / "briefs").mkdir()
            (root / "data").mkdir()
            (root / "data" / "10-arc-ledger.md").write_text(
                "## A001 — Draft arc\n"
                "- Planned range: C001-C002\n"
                "- Approval state and authority: APPROVED — authority=USER — approved-on=2026-09-03\n",
                encoding="utf-8",
            )
            draft = root / "drafts" / "C001.md"
            draft.write_text("working draft\n", encoding="utf-8")
            brief = root / "briefs" / "C001-execution-brief.md"
            provisional_brief = execution_brief_text(digest="0" * 64).replace(
                "chapters/C001.md", "drafts/C001.md"
            )
            brief.write_text(provisional_brief, encoding="utf-8")
            _, writer_hash = validator.execution_brief_issues(
                root, chapter_number=1
            )
            assert writer_hash is not None
            brief.write_text(
                provisional_brief.replace("0" * 64, writer_hash),
                encoding="utf-8",
            )
            row = [
                "C001",
                f"v1 {validator.sha256(draft)}",
                writer_hash,
                "WORKING_APPROVED",
                "continuity=PASS; narrative=PASS; line-and-voice=PASS; reader-pull=SUFFICIENT_PULL",
                "NONE—no unresolved proposal remains",
            ]
            controls = f"""- Composition-mode authority: provisional-manuscript
- Canon base and canonical waterline: C000
- Current draft range: C001-C001
- Last reviewed draft snapshot SHA-256: {validator.draft_snapshot_sha256([(1, draft)])}
- Superseded-snapshot history location: drafts/history
"""
            self.assertEqual(
                validator.draft_state_control_issues(
                    controls, expected_canon_base=0, drafts=[(1, draft)]
                ),
                [],
            )
            contradictory_controls = controls.replace(
                "- Composition-mode authority: provisional-manuscript",
                "- Composition-mode authority: NOT provisional-manuscript\n"
                "- Composition-mode authority: provisional-manuscript",
            ).replace(
                "- Canon base and canonical waterline: C000",
                "- Canon base and canonical waterline: C000; C001 is canon",
            )
            contradictory_issues = validator.draft_state_control_issues(
                contradictory_controls,
                expected_canon_base=0,
                drafts=[(1, draft)],
            )
            self.assertIn(
                "draft_state_authority_field_count_invalid", contradictory_issues
            )
            self.assertIn("draft_state_canon_base_mismatch", contradictory_issues)
            self.assertEqual(
                validator.provisional_draft_row_issues(
                    root,
                    number=1,
                    path=draft,
                    row=row,
                    reader_pull_effective_from=1,
                ),
                [],
            )
            exact_header = (
                "## Current draft index\n\n"
                "| Draft | Version and text hash | Writer-input snapshot SHA-256 | "
                "Working approval | Reviews tied to both hashes | Unresolved proposals |\n"
                "|---|---|---|---|---|---|\n"
            )
            self.assertEqual(
                validator.draft_state_table_header_issues(exact_header), []
            )
            placeholder_row = (
                exact_header
                + "| C### | v# hash | hash | WORKING_APPROVED | reviews | proposals |\n"
            )
            self.assertIn(
                "draft_state_table_row_invalid",
                validator.draft_state_table_header_issues(placeholder_row),
            )
            seven_cell_row = (
                exact_header
                + "| C001 | v1 hash | hash | WORKING_APPROVED | reviews | proposals | extra |\n"
            )
            self.assertIn(
                "draft_state_table_row_invalid",
                validator.draft_state_table_header_issues(seven_cell_row),
            )
            self.assertIn(
                "draft_state_table_header_invalid",
                validator.draft_state_table_header_issues(
                    "## Current draft index\n\n"
                    "| Draft | Version and text hash | Working approval | Reviews | Proposals |\n"
                    "|---|---|---|---|---|\n"
                ),
            )
            misplaced = exact_header.replace(
                "## Current draft index\n\n", "## Other table\n\n"
            ) + "\n## Current draft index\n\n| C001 | x | y | z | q | r |\n"
            self.assertIn(
                "draft_state_table_header_invalid",
                validator.draft_state_table_header_issues(misplaced),
            )
            self.assertEqual(
                validator.provisional_draft_row_issues(
                    root,
                    number=1,
                    path=draft,
                    row=row[:5],
                    reader_pull_effective_from=1,
                ),
                ["invalid_draft_state_row:C001"],
            )
            bad_writer = row.copy()
            bad_writer[2] = "f" * 64
            self.assertIn(
                "draft_writer_input_hash_mismatch_in_state_row:C001",
                validator.provisional_draft_row_issues(
                    root,
                    number=1,
                    path=draft,
                    row=bad_writer,
                    reader_pull_effective_from=1,
                ),
            )
            shifted = row.copy()
            shifted[3] = "PENDING"
            shifted[4] = "continuity=PASS"
            shifted[5] = "TBD"
            shifted_issues = validator.provisional_draft_row_issues(
                root,
                number=1,
                path=draft,
                row=shifted,
                reader_pull_effective_from=1,
            )
            self.assertIn("draft_not_working_approved:C001", shifted_issues)
            self.assertIn(
                "draft_reviews_not_bound_as_accepted:C001", shifted_issues
            )
            self.assertIn(
                "draft_unresolved_proposals_missing:C001", shifted_issues
            )

    def test_provisional_freeze_binds_scale_report_and_current_draft_hashes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "drafts").mkdir()
            (root / "reviews").mkdir()
            (root / "data").mkdir()
            (root / "data" / "10-arc-ledger.md").write_text(
                "## A001 — Freeze test\n- Planned range: C001-C002\n",
                encoding="utf-8",
            )
            drafts: list[tuple[int, Path]] = []
            for number in (1, 2):
                path = root / "drafts" / f"C{number:03d}.md"
                path.write_text(f"draft {number}\n", encoding="utf-8")
                drafts.append((number, path))
            bound = "; ".join(
                f"C{number:03d}={validator.sha256(path)}"
                for number, path in drafts
            )
            scale = root / "reviews" / "A001-narrative-audit.md"
            scale.write_text(
                f"""# A001 narrative audit
Scale: STRUCTURAL_UNIT
Range: C001-C002
Verdict: PASS

## Sources and constitution route
- Verified range and chapter hashes: C001-C002 | {bound}

## Required dimensions
- provisional arc readiness and consequence
  - Conclusion: the complete draft range reaches its intended exit
  - Exact chapter and text evidence, including counterevidence: both bound drafts and the unresolved resistance were checked
  - Impact at this scale: dependent drafting can rely on the frozen outcome
  - Minimum correction: None—checked exact evidence and no correction is required

## Open design or author decisions
- None—checked the approved range and no open author decision remains
""",
                encoding="utf-8",
            )
            continuity = root / "reviews" / "A001-continuity-audit.md"
            continuity.write_text(
                f"""# A001 continuity audit
Scale: STRUCTURAL_UNIT
Range: C001-C002
Verdict: PASS

## Sources, hashes, and verified range
- Verified range and chapter hashes: C001-C002 | {bound}

## Required dimensions
- provisional range continuity and boundary state
  - Conclusion: the two drafts form one continuous factual range
  - Exact chapter and project-file evidence: both bound draft hashes and their shared boundary were checked
  - Impact at this scale: no cross-draft continuity blocker remains
  - Minimum correction: None—checked exact evidence and no correction is required

## Unresolved authority or source blockers
- None—checked the bound sources and no unresolved blocker remains
""",
                encoding="utf-8",
            )
            narrative_template = scale.read_text(encoding="utf-8")
            continuity_template = continuity.read_text(encoding="utf-8")
            rows = "\n".join(
                f"| C{number:03d} | v1 {validator.sha256(path)} | {'1' * 64} | WORKING_APPROVED | continuity=PASS; narrative=PASS; line-and-voice=PASS | NONE—no unresolved proposal remains |"
                for number, path in drafts
            )
            draft_state = (
                "## Current draft index\n\n"
                "| Draft | Version and text hash | Writer-input snapshot SHA-256 | Working approval | Reviews tied to both hashes | Unresolved proposals |\n"
                "|---|---|---|---|---|---|\n"
                f"{rows}\n\n"
                "## Promotion state\n\n"
                f"- Candidate freeze range and exact hashes: C001-C002 | {bound}\n"
                "- Boundary review required: "
                f"continuity=reviews/A001-continuity-audit.md@{validator.sha256(continuity)}"
                " | narrative="
                f"reviews/A001-narrative-audit.md@{validator.sha256(scale)}\n"
                "- Promotion blockers: NONE—checked the frozen range and no promotion blocker remains\n"
            )
            self.assertEqual(
                validator.provisional_freeze_issues(
                    root,
                    draft_state=draft_state,
                    freeze_kind="arc",
                    chapters=[],
                    drafts=drafts,
                ),
                [],
            )
            stale = draft_state.replace(validator.sha256(scale), "0" * 64)
            self.assertTrue(
                any(
                    "evidence_hash_mismatch" in issue
                    for issue in validator.provisional_freeze_issues(
                        root,
                        draft_state=stale,
                        freeze_kind="arc",
                        chapters=[],
                        drafts=drafts,
                    )
                )
            )
            self.assertIn(
                "arc_boundary_scale_report:PROVISIONAL-FREEZE_scale_not_allowed_for_freeze",
                validator.provisional_freeze_issues(
                    root,
                    draft_state=draft_state,
                    freeze_kind="volume",
                    chapters=[],
                    drafts=drafts,
                ),
            )
            contradictory_proposal = draft_state.replace(
                "NONE—no unresolved proposal remains",
                "NONE—no unresolved proposal remains, but author must decide",
                1,
            )
            self.assertIn(
                "draft_freeze_unresolved_proposals:C001",
                validator.provisional_freeze_issues(
                    root,
                    draft_state=contradictory_proposal,
                    freeze_kind="arc",
                    chapters=[],
                    drafts=drafts,
                ),
            )
            contradictory_blocker = draft_state.replace(
                "NONE—checked the frozen range and no promotion blocker remains",
                "NONE—checked the frozen range and no promotion blocker remains, except approval is missing",
            )
            self.assertIn(
                "draft_promotion_blockers_not_clear",
                validator.provisional_freeze_issues(
                    root,
                    draft_state=contradictory_blocker,
                    freeze_kind="arc",
                    chapters=[],
                    drafts=drafts,
                ),
            )
            contradictory_open = narrative_template.replace(
                "no open author decision remains",
                "no open author decision remains, but author must choose",
            )
            scale.write_text(contradictory_open, encoding="utf-8")
            contradictory_open_state = re.sub(
                r"narrative=reviews/A001-narrative-audit\.md@[0-9a-f]{64}",
                "narrative=reviews/A001-narrative-audit.md@"
                + validator.sha256(scale),
                draft_state,
            )
            self.assertIn(
                "arc_boundary_scale_report:PROVISIONAL-FREEZE_open_decisions_invalid",
                validator.provisional_freeze_issues(
                    root,
                    draft_state=contradictory_open_state,
                    freeze_kind="arc",
                    chapters=[],
                    drafts=drafts,
                ),
            )
            scale.write_text(narrative_template, encoding="utf-8")
            unresolved_dimension = narrative_template.replace(
                "the complete draft range reaches its intended exit",
                "author_decision_required — the intended exit remains unresolved",
            )
            scale.write_text(unresolved_dimension, encoding="utf-8")
            unresolved_dimension_state = re.sub(
                r"narrative=reviews/A001-narrative-audit\.md@[0-9a-f]{64}",
                "narrative=reviews/A001-narrative-audit.md@"
                + validator.sha256(scale),
                draft_state,
            )
            self.assertIn(
                "arc_boundary_scale_report:PROVISIONAL-FREEZE_required_dimensions_invalid",
                validator.provisional_freeze_issues(
                    root,
                    draft_state=unresolved_dimension_state,
                    freeze_kind="arc",
                    chapters=[],
                    drafts=drafts,
                ),
            )
            scale.write_text(narrative_template, encoding="utf-8")
            open_decision = scale.read_text(encoding="utf-8").replace(
                "- None—checked the approved range and no open author decision remains",
                "- The author must choose whether the sisters separate",
            )
            scale.write_text(open_decision, encoding="utf-8")
            open_state = re.sub(
                r"narrative=reviews/A001-narrative-audit\.md@[0-9a-f]{64}",
                "narrative=reviews/A001-narrative-audit.md@"
                + validator.sha256(scale),
                draft_state,
            )
            self.assertIn(
                "arc_boundary_scale_report:PROVISIONAL-FREEZE_open_decisions_invalid",
                validator.provisional_freeze_issues(
                    root,
                    draft_state=open_state,
                    freeze_kind="arc",
                    chapters=[],
                    drafts=drafts,
                ),
            )
            unresolved = draft_state.replace(
                "NONE—no unresolved proposal remains",
                "P001—author choice remains",
                1,
            )
            self.assertIn(
                "draft_freeze_unresolved_proposals:C001",
                validator.provisional_freeze_issues(
                    root,
                    draft_state=unresolved,
                    freeze_kind="arc",
                    chapters=[],
                    drafts=drafts,
                ),
            )
            blocked = draft_state.replace(
                "NONE—checked the frozen range and no promotion blocker remains",
                "P001—approval mapping remains unresolved",
            )
            self.assertIn(
                "draft_promotion_blockers_not_clear",
                validator.provisional_freeze_issues(
                    root,
                    draft_state=blocked,
                    freeze_kind="arc",
                    chapters=[],
                    drafts=drafts,
                ),
            )
            volume_continuity = root / "reviews" / "V001-continuity-audit.md"
            volume_narrative = root / "reviews" / "V002-narrative-audit.md"
            volume_continuity.write_text(
                continuity_template.replace("A001", "V001").replace(
                    "STRUCTURAL_UNIT", "LONG-ARC_OR_VOLUME"
                ),
                encoding="utf-8",
            )
            volume_narrative.write_text(
                narrative_template.replace("A001", "V002").replace(
                    "STRUCTURAL_UNIT", "LONG-ARC_OR_VOLUME"
                ),
                encoding="utf-8",
            )
            volume_state = re.sub(
                r"continuity=reviews/A001-continuity-audit\.md@[0-9a-f]{64}"
                r" \| narrative=reviews/A001-narrative-audit\.md@[0-9a-f]{64}",
                "continuity=reviews/V001-continuity-audit.md@"
                + validator.sha256(volume_continuity)
                + " | narrative=reviews/V002-narrative-audit.md@"
                + validator.sha256(volume_narrative),
                draft_state,
            )
            self.assertIn(
                "draft_boundary_review_pair_scope_mismatch",
                validator.provisional_freeze_issues(
                    root,
                    draft_state=volume_state,
                    freeze_kind="volume",
                    chapters=[],
                    drafts=drafts,
                ),
            )
        self.assertEqual(
            validator.validate_forward_gate(
                label="reader_pull_review",
                effective_from=41,
                basis="forward-migration",
                locked_numbers=list(range(1, 45)),
                draft_numbers=[45],
            ),
            [],
        )

    def test_workflow_gate_baseline_blocks_forward_drift(self) -> None:
        baseline = validator.parse_workflow_gate_baseline(
            "reader-pull=forward-migration@C041 | "
            "narrative-execution=forward-migration@C041 | "
            "recorded-on=2026-09-03"
        )
        self.assertIsNotNone(baseline)
        assert baseline is not None
        self.assertTrue(
            validator.gate_baseline_matches(
                current_basis="forward-migration",
                current_chapter=41,
                baseline_basis=str(baseline["reader_basis"]),
                baseline_chapter=int(baseline["reader_chapter"]),
            )
        )
        self.assertFalse(
            validator.gate_baseline_matches(
                current_basis="forward-migration",
                current_chapter=44,
                baseline_basis=str(baseline["reader_basis"]),
                baseline_chapter=int(baseline["reader_chapter"]),
            )
        )
        self.assertFalse(
            validator.gate_baseline_matches(
                current_basis="author-approved-retrospective",
                current_chapter=20,
                baseline_basis=str(baseline["reader_basis"]),
                baseline_chapter=int(baseline["reader_chapter"]),
            )
        )
        retrospective = validator.parse_workflow_gate_baseline(
            "reader-pull=author-approved-retrospective@C020 | "
            "narrative-execution=author-approved-retrospective@C020 | "
            "recorded-on=2026-09-03"
        )
        assert retrospective is not None
        self.assertTrue(
            validator.gate_baseline_matches(
                current_basis="author-approved-retrospective",
                current_chapter=20,
                baseline_basis=str(retrospective["reader_basis"]),
                baseline_chapter=int(retrospective["reader_chapter"]),
            )
        )

    def test_legacy_v1_compatibility_ends_permanently_on_adoption(self) -> None:
        self.assertTrue(
            validator.legacy_v1_compatibility_allowed(12, {12, 19}, set())
        )
        self.assertFalse(
            validator.legacy_v1_compatibility_allowed(12, {12, 19}, {12})
        )
        self.assertFalse(
            validator.legacy_v1_compatibility_allowed(20, {12, 19}, set())
        )

    def test_candidate_scope_supports_append_replacement_and_mixed_change(self) -> None:
        numbers = list(range(1, 42))
        self.assertEqual(
            validator.candidate_scope_issues(numbers, (41, 41), 40), []
        )
        self.assertEqual(
            validator.candidate_scope_issues(numbers[:-1], (20, 20), 40), []
        )
        self.assertEqual(
            validator.candidate_scope_issues(numbers, (20, 41), 40), []
        )
        self.assertIn(
            "candidate_scope_does_not_cover_complete_appended_suffix",
            validator.candidate_scope_issues(numbers, (20, 20), 40),
        )

    def test_core_reviews_begin_only_at_narrative_gate(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            reviews = root / "reviews"
            reviews.mkdir()
            before = root / "C040.md"
            after = root / "C041.md"
            before.write_text("legacy chapter\n", encoding="utf-8")
            after.write_text("prospective chapter\n", encoding="utf-8")
            digest = validator.sha256(after)
            for kind in ("continuity", "narrative", "line-voice"):
                (reviews / f"C041-{kind}.md").write_text(
                    core_report(
                        kind,
                        digest,
                        chapter_id="C041",
                        source_path="C041.md",
                    ),
                    encoding="utf-8",
                )
            files = [(40, before), (41, after)]
            self.assertEqual(
                validator.review_report_issues(root, files, 41, None, None), []
            )
            (reviews / "C041-line-voice.md").unlink()
            self.assertIn(
                "missing_review:C041:line-voice",
                validator.review_report_issues(root, files, 41, None, None),
            )

    def test_core_review_shells_and_unevidenced_fields_cannot_pass(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "chapters").mkdir()
            (root / "reviews").mkdir()
            chapter = root / "chapters" / "C001.md"
            chapter.write_text("reviewed prose\n", encoding="utf-8")
            digest = validator.sha256(chapter)
            shell = f"Verdict: PASS\nText SHA-256: {digest}\n"
            for kind in ("continuity", "narrative", "line-voice"):
                (root / "reviews" / f"C001-{kind}.md").write_text(
                    shell, encoding="utf-8"
                )
            shell_issues = validator.review_report_issues(
                root, [(1, chapter)], 1, None, None
            )
            self.assertEqual(
                sum("review_title_invalid:C001" in issue for issue in shell_issues),
                3,
            )

            for kind in ("continuity", "narrative", "line-voice"):
                (root / "reviews" / f"C001-{kind}.md").write_text(
                    core_report(kind, digest), encoding="utf-8"
                )
            self.assertEqual(
                validator.review_report_issues(
                    root, [(1, chapter)], 1, None, None
                ),
                [],
            )

            continuity = root / "reviews" / "C001-continuity.md"
            moved_header = continuity.read_text(encoding="utf-8")
            moved_header = moved_header.replace(
                f"Verdict: PASS\nText SHA-256: {digest}\n", "", 1
            ).replace(
                "## Sources and hashes\n",
                "## Sources and hashes\n"
                f"Verdict: PASS\nText SHA-256: {digest}\n",
                1,
            )
            continuity.write_text(moved_header, encoding="utf-8")
            self.assertIn(
                "review_header_schema_invalid:C001:continuity",
                validator.review_report_issues(
                    root, [(1, chapter)], 1, None, None
                ),
            )
            continuity.write_text(
                core_report("continuity", digest), encoding="utf-8"
            )
            contradictory_blockers = continuity.read_text(
                encoding="utf-8"
            ).replace(
                "no authority conflict or blocker remains",
                "no authority conflict or blocker remains, but approval is missing",
            )
            continuity.write_text(contradictory_blockers, encoding="utf-8")
            self.assertIn(
                "review_blockers_section_invalid:C001:continuity",
                validator.review_report_issues(
                    root, [(1, chapter)], 1, None, None
                ),
            )
            continuity.write_text(
                core_report("continuity", digest), encoding="utf-8"
            )

            narrative = root / "reviews" / "C001-narrative.md"
            narrative.write_text(
                narrative.read_text(encoding="utf-8").replace(
                    "- KEEP / COMPRESS / MERGE / CUT: KEEP",
                    "- KEEP / COMPRESS / MERGE / CUT: RETAIN",
                ),
                encoding="utf-8",
            )
            self.assertIn(
                "review_scene_disposition_invalid:C001:narrative",
                validator.review_report_issues(
                    root, [(1, chapter)], 1, None, None
                ),
            )
            narrative.write_text(core_report("narrative", digest), encoding="utf-8")
            narrative.write_text(
                narrative.read_text(encoding="utf-8").replace(
                    "the cited chapter bytes establish this finding",
                    "PASS",
                    1,
                ),
                encoding="utf-8",
            )
            self.assertTrue(
                any(
                    "review_field_empty:C001:narrative:exact_text_evidence" in issue
                    for issue in validator.review_report_issues(
                        root, [(1, chapter)], 1, None, None
                    )
                )
            )
            narrative.write_text(core_report("narrative", digest), encoding="utf-8")

            line_voice = root / "reviews" / "C001-line-voice.md"
            line_voice.write_text(
                line_voice.read_text(encoding="utf-8").replace(
                    "distinct — bound wording — voice remains legible — "
                    "None—checked exact evidence and no correction is required",
                    "PASS",
                    1,
                ),
                encoding="utf-8",
            )
            self.assertTrue(
                any(
                    "review_four_part_finding_invalid:C001:line-voice" in issue
                    for issue in validator.review_report_issues(
                        root, [(1, chapter)], 1, None, None
                    )
                )
            )
            line_voice.write_text(
                core_report("line-voice", digest), encoding="utf-8"
            )

            continuity.write_text(
                continuity.read_text(encoding="utf-8").replace(
                    f"chapters/C001.md@{digest}",
                    f"chapters/C001.md@{'0' * 64}",
                ),
                encoding="utf-8",
            )
            self.assertTrue(
                any(
                    "review_sources:C001:continuity_evidence_hash_mismatch" in issue
                    for issue in validator.review_report_issues(
                        root, [(1, chapter)], 1, None, None
                    )
                )
            )
            parallel = root / "reviews" / "C001-continuity-v2.md"
            parallel.write_text(core_report("continuity", digest), encoding="utf-8")
            self.assertIn(
                "parallel_current_review:C001:continuity:C001-continuity-v2.md",
                validator.review_report_issues(
                    root, [(1, chapter)], 1, None, None
                ),
            )

    def test_materially_revised_pre_gate_chapter_adopts_all_current_reviews(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            reviews = root / "reviews"
            reviews.mkdir()
            (root / "chapters").mkdir()
            chapter = root / "chapters" / "C020.md"
            chapter.write_text("replacement chapter\n", encoding="utf-8")
            digest = validator.sha256(chapter)
            for kind in ("continuity", "narrative", "line-voice"):
                (reviews / f"C020-{kind}.md").write_text(
                    core_report(kind, digest, chapter_id="C020"),
                    encoding="utf-8",
                )
            pull = blind_report(chapter_id="C020", text_hash=digest)
            (reviews / "C020-reader-pull.md").write_bytes(pull)
            self.assertEqual(
                validator.review_report_issues(
                    root,
                    [(20, chapter)],
                    41,
                    41,
                    41,
                    {20},
                ),
                [],
            )

    def test_execution_brief_digest_binds_a_c_and_all_four_reports(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for directory in ("chapters", "briefs", "reviews", "data"):
                (root / directory).mkdir()
            (root / "data" / "10-arc-ledger.md").write_text(
                "## A001 — Test arc\n"
                "- Planned range: C001-C002\n"
                "- Approval state and authority: APPROVED — authority=USER — approved-on=2026-09-03\n",
                encoding="utf-8",
            )
            chapter = root / "chapters" / "C001.md"
            chapter.write_text("The sisters opened the letter.\n", encoding="utf-8")
            brief = root / "briefs" / "C001-execution-brief.md"
            brief.write_text(
                execution_brief_text(digest="0" * 64), encoding="utf-8"
            )
            initial_issues, digest = validator.execution_brief_issues(
                root, chapter_number=1
            )
            self.assertIn(
                "execution_brief_writer_input_hash_mismatch:C001", initial_issues
            )
            assert digest is not None
            brief.write_text(
                execution_brief_text(digest=digest), encoding="utf-8"
            )
            self.assertEqual(
                validator.execution_brief_issues(root, chapter_number=1),
                ([], digest),
            )
            duplicate_approval = execution_brief_text(digest="0" * 64).replace(
                "- Approval-surface snapshot SHA-256: NONE—no serial candidate approval snapshot\n",
                "- Approval-surface snapshot SHA-256: NONE—no serial candidate approval snapshot\n"
                "- Approval-surface snapshot SHA-256: NONE—no serial candidate approval snapshot\n",
            )
            brief.write_text(duplicate_approval, encoding="utf-8")
            self.assertIn(
                "execution_brief_approval_surface_snapshot_count_invalid:C001",
                validator.execution_brief_issues(root, chapter_number=1)[0],
            )
            brief.write_text(
                execution_brief_text(digest=digest), encoding="utf-8"
            )
            legacy_v1 = execution_brief_text(digest="0" * 64).replace(
                "- Status and approval scope: APPROVED for C001 within A001 | C001-C002\n",
                "- Status and approval scope: legacy approved chapter handoff\n",
            ).replace(
                "- Approval-surface snapshot SHA-256: NONE—no serial candidate approval snapshot\n",
                "",
            )
            brief.write_text(legacy_v1, encoding="utf-8")
            legacy_issues, legacy_digest = validator.execution_brief_issues(
                root, chapter_number=1, allow_legacy_v1=True
            )
            self.assertIn(
                "execution_brief_writer_input_hash_mismatch:C001", legacy_issues
            )
            assert legacy_digest is not None
            brief.write_text(
                legacy_v1.replace("0" * 64, legacy_digest, 1),
                encoding="utf-8",
            )
            self.assertEqual(
                validator.execution_brief_issues(
                    root, chapter_number=1, allow_legacy_v1=True
                ),
                ([], legacy_digest),
            )
            self.assertIn(
                "execution_brief_v2_approval_surface_required:C001",
                validator.execution_brief_issues(
                    root,
                    chapter_number=1,
                    allow_legacy_v1=validator.legacy_v1_compatibility_allowed(
                        1, {1}, {1}
                    ),
                )[0],
            )
            brief.write_text(
                execution_brief_text(digest=digest), encoding="utf-8"
            )
            unresolved_status = execution_brief_text(digest="0" * 64).replace(
                "APPROVED for C001 within A001 | C001-C002",
                "AUTHOR_DECISION_REQUIRED — C999",
            )
            brief.write_text(unresolved_status, encoding="utf-8")
            _, unresolved_digest = validator.execution_brief_issues(
                root, chapter_number=1
            )
            assert unresolved_digest is not None
            brief.write_text(
                unresolved_status.replace("0" * 64, unresolved_digest, 1),
                encoding="utf-8",
            )
            self.assertIn(
                "execution_brief_status_invalid:C001",
                validator.execution_brief_issues(root, chapter_number=1)[0],
            )
            brief.write_text(
                execution_brief_text(digest=digest), encoding="utf-8"
            )
            wrong_scope = execution_brief_text(digest=digest).replace(
                "A001 | C001-C002", "A999 | C001-C999"
            )
            brief.write_text(wrong_scope, encoding="utf-8")
            self.assertIn(
                "execution_brief_structural_scope_mismatch:C001",
                validator.execution_brief_issues(root, chapter_number=1)[0],
            )
            brief.write_text(
                execution_brief_text(digest=digest), encoding="utf-8"
            )

            brief.write_text(
                execution_brief_text(
                    digest=digest, editor_note="a different private route rationale"
                ),
                encoding="utf-8",
            )
            self.assertEqual(
                validator.execution_brief_issues(root, chapter_number=1),
                ([], digest),
            )

            text_hash = validator.sha256(chapter)
            for kind in ("continuity", "narrative", "line-voice"):
                (root / "reviews" / f"C001-{kind}.md").write_text(
                    core_report(kind, text_hash, writer_hash=digest),
                    encoding="utf-8",
                )
            reader = blind_report(text_hash=text_hash, writer_hash=digest)
            (root / "reviews" / "C001-reader-pull.md").write_bytes(reader)
            self.assertEqual(
                validator.review_report_issues(
                    root,
                    [(1, chapter)],
                    1,
                    1,
                    1,
                    {1},
                    {1: digest},
                ),
                [],
            )

            changed = brief.read_text(encoding="utf-8").replace(
                "care for the sisters under credible uncertainty",
                "judgment of the sisters under credible uncertainty",
            )
            brief.write_text(changed, encoding="utf-8")
            changed_issues, changed_digest = validator.execution_brief_issues(
                root, chapter_number=1
            )
            self.assertIn(
                "execution_brief_writer_input_hash_mismatch:C001", changed_issues
            )
            assert changed_digest is not None and changed_digest != digest
            report_issues = validator.review_report_issues(
                root,
                [(1, chapter)],
                1,
                1,
                1,
                {1},
                {1: changed_digest},
            )
            self.assertEqual(
                sum("review_writer_input_hash_mismatch" in issue for issue in report_issues),
                4,
            )

            forbidden = execution_brief_text(digest=digest).replace(
                "NONE—no eligible prior prose",
                f"chapters/C001.md@{text_hash}",
            )
            brief.write_text(forbidden, encoding="utf-8")
            self.assertIn(
                "execution_brief_authorized_output_target:C001:chapters/C001.md",
                validator.execution_brief_issues(root, chapter_number=1)[0],
            )

            second = root / "chapters" / "C002.md"
            second.write_text("The reply arrived at dusk.\n", encoding="utf-8")
            source_binding = f"chapters/C001.md@{text_hash}"
            second_text = execution_brief_text(digest="0" * 64).replace(
                "C001", "C002"
            ).replace(
                "A001 | C002-C002", "A001 | C001-C002"
            ).replace("NONE—no eligible prior prose", source_binding)
            second_brief = root / "briefs" / "C002-execution-brief.md"
            second_brief.write_text(second_text, encoding="utf-8")
            _, second_digest = validator.execution_brief_issues(
                root, chapter_number=2
            )
            assert second_digest is not None
            second_brief.write_text(
                second_text.replace("0" * 64, second_digest, 1),
                encoding="utf-8",
            )
            self.assertEqual(
                validator.execution_brief_issues(root, chapter_number=2),
                ([], second_digest),
            )
            second_brief.write_text(
                second_brief.read_text(encoding="utf-8").replace(
                    text_hash, "0" * 64, 1
                ),
                encoding="utf-8",
            )
            self.assertTrue(
                any(
                    "authorized_sources_evidence_hash_mismatch" in issue
                    for issue in validator.execution_brief_issues(
                        root, chapter_number=2
                    )[0]
                )
            )

            (root / "drafts").mkdir()
            promoted_draft = root / "drafts" / "C001.md"
            promoted_draft.write_bytes(chapter.read_bytes())
            historical_target = execution_brief_text(digest="0" * 64).replace(
                "chapters/C001.md", "drafts/C001.md"
            )
            brief.write_text(historical_target, encoding="utf-8")
            _, historical_digest = validator.execution_brief_issues(
                root, chapter_number=1
            )
            assert historical_digest is not None
            brief.write_text(
                historical_target.replace("0" * 64, historical_digest, 1),
                encoding="utf-8",
            )
            promoted_draft.unlink()
            self.assertEqual(
                validator.execution_brief_issues(root, chapter_number=1),
                ([], historical_digest),
            )
            promoted_draft.symlink_to("does-not-exist.md")
            self.assertIn(
                "execution_brief_target_invalid:C001",
                validator.execution_brief_issues(root, chapter_number=1)[0],
            )

    def test_candidate_writer_brief_requires_v2_but_preserves_historical_v1(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            live = Path(temporary)
            candidate = live / "staging" / "current-candidate"
            for directory in ("chapters", "briefs", "data", "staging"):
                (candidate / directory).mkdir(parents=True, exist_ok=True)
            first = candidate / "chapters" / "C001.md"
            second = candidate / "chapters" / "C002.md"
            first.write_text("Old canonical prose.\n", encoding="utf-8")
            second.write_text("Candidate prose.\n", encoding="utf-8")
            (candidate / "data" / "10-arc-ledger.md").write_text(
                "## A001 — Approved arc\n"
                "- Planned range: C001-C002\n"
                "- Approval state and authority: APPROVED — authority=USER — approved-on=2026-09-03\n",
                encoding="utf-8",
            )
            approval_surface = "3" * 64
            (candidate / "staging" / "live-base-waterline.sha256").write_text(
                f"{'2' * 64}  data/08-archive-waterline.md\n"
                f"{approval_surface}  approval-surface\n",
                encoding="ascii",
            )

            first_v1 = execution_brief_text(digest="0" * 64).replace(
                "- Status and approval scope: APPROVED for C001 within A001 | C001-C002\n",
                "- Status and approval scope: legacy approved chapter handoff\n",
            ).replace(
                "- Approval-surface snapshot SHA-256: NONE—no serial candidate approval snapshot\n",
                "",
            )
            first_brief = candidate / "briefs" / "C001-execution-brief.md"
            first_brief.write_text(first_v1, encoding="utf-8")
            _, first_digest = validator.execution_brief_issues(
                candidate,
                chapter_number=1,
                candidate_writer_numbers={2},
                allow_legacy_v1=True,
            )
            assert first_digest is not None
            first_brief.write_text(
                first_v1.replace("0" * 64, first_digest, 1), encoding="utf-8"
            )
            self.assertEqual(
                validator.execution_brief_issues(
                    candidate,
                    chapter_number=1,
                    candidate_writer_numbers={2},
                    allow_legacy_v1=True,
                ),
                ([], first_digest),
            )

            source = f"chapters/C001.md@{validator.sha256(first)}"
            second_v2 = (
                execution_brief_text(digest="0" * 64)
                .replace("C001", "C002")
                .replace("A001 | C002-C002", "A001 | C001-C002")
                .replace("NONE—no eligible prior prose", source)
                .replace(
                    "NONE—no serial candidate approval snapshot", approval_surface
                )
            )
            second_brief = candidate / "briefs" / "C002-execution-brief.md"
            second_brief.write_text(second_v2, encoding="utf-8")
            _, second_digest = validator.execution_brief_issues(
                candidate, chapter_number=2, candidate_writer_numbers={2}
            )
            assert second_digest is not None
            second_brief.write_text(
                second_v2.replace("0" * 64, second_digest, 1), encoding="utf-8"
            )
            self.assertEqual(
                validator.execution_brief_issues(
                    candidate, chapter_number=2, candidate_writer_numbers={2}
                ),
                ([], second_digest),
            )

            future_source = (
                execution_brief_text(digest="0" * 64)
                .replace(
                    "NONE—no eligible prior prose",
                    f"chapters/C002.md@{validator.sha256(second)}",
                )
                .replace(
                    "NONE—no serial candidate approval snapshot", approval_surface
                )
            )
            first_brief.write_text(future_source, encoding="utf-8")
            self.assertIn(
                "execution_brief_candidate_future_prose_forbidden:C001:chapters/C002.md",
                validator.execution_brief_issues(
                    candidate,
                    chapter_number=1,
                    candidate_writer_numbers={1, 2},
                    allow_legacy_v1=True,
                )[0],
            )
            first_brief.write_text(
                first_v1.replace("0" * 64, first_digest, 1), encoding="utf-8"
            )

            downgraded = second_brief.read_text(encoding="utf-8").replace(
                f"- Approval-surface snapshot SHA-256: {approval_surface}\n", ""
            )
            second_brief.write_text(downgraded, encoding="utf-8")
            downgraded_issues, _ = validator.execution_brief_issues(
                candidate, chapter_number=2, candidate_writer_numbers={2}
            )
            self.assertIn(
                "execution_brief_candidate_approval_surface_mismatch:C002",
                downgraded_issues,
            )
            second_brief.write_text(
                second_v2.replace("0" * 64, second_digest, 1), encoding="utf-8"
            )
            bad_heading = second_brief.read_text(encoding="utf-8").replace(
                "## C. Writer-facing execution subset — pass only this section with section A and A-listed prose",
                "## C. Writer-facing execution subset",
            )
            second_brief.write_text(bad_heading, encoding="utf-8")
            self.assertIn(
                "execution_brief_section_count_invalid:C002",
                validator.execution_brief_issues(
                    candidate, chapter_number=2, candidate_writer_numbers={2}
                )[0],
            )

    def test_candidate_live_anchor_enforces_scope_manifest_and_adoption_state(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            live = Path(temporary)
            candidate = live / "staging" / "current-candidate"
            for project in (live, candidate):
                (project / "chapters").mkdir(parents=True, exist_ok=True)
                (project / "data").mkdir(parents=True, exist_ok=True)
                (project / "manifest").mkdir(parents=True, exist_ok=True)
                (project / "data" / "00-project-rules.md").write_text(
                    "current_direction_scope: C001-C002\n"
                    "archive_mode: explicit-approval\n",
                    encoding="utf-8",
                )
                (project / "data" / "01-master-outline.md").write_text(
                    "approved fixed outcome\n", encoding="utf-8"
                )
                (project / "data" / "09-narrative-contract.md").write_text(
                    "approved stable contract\n", encoding="utf-8"
                )
            write_shared_candidate_arc_authority(live, candidate)
            live_chapter = live / "chapters" / "C001.md"
            candidate_chapter = candidate / "chapters" / "C001.md"
            live_chapter.write_text("old canonical bytes\n", encoding="utf-8")
            candidate_chapter.write_bytes(live_chapter.read_bytes())
            appended = candidate / "chapters" / "C002.md"
            appended.write_text("new appended chapter\n", encoding="utf-8")
            baseline = (
                "reader-pull=forward-migration@C002 | "
                "narrative-execution=forward-migration@C002 | "
                "recorded-on=2026-09-03"
            )
            waterline = f"""verified_through: C001
canon_approval_scope: C001-C001
canon_approval_recorded_on: 2026-09-03
workflow_gate_baseline: {baseline}
current_workflow_adopted_chapters: NONE
"""
            for project in (live, candidate):
                (project / "data" / "08-archive-waterline.md").write_text(
                    waterline, encoding="utf-8"
                )
            write_live_base_anchor(
                candidate, live / "data" / "08-archive-waterline.md"
            )
            (live / "manifest" / "chapter-hashes.sha256").write_text(
                f"{validator.sha256(live_chapter)}  chapters/C001.md\n",
                encoding="utf-8",
            )
            (candidate / "manifest" / "chapter-hashes.sha256").write_text(
                f"{validator.sha256(candidate_chapter)}  chapters/C001.md\n"
                f"{validator.sha256(appended)}  chapters/C002.md\n",
                encoding="utf-8",
            )
            result = validator.candidate_live_anchor_issues(
                candidate,
                numbers=[1, 2],
                candidate_scope=(2, 2),
                candidate_waterline_text=waterline,
                promotion_ready=False,
                adoption_cutoff=2,
            )
            self.assertEqual(result, ([], 1, set(), set(), set()))

            candidate_arc = candidate / "data" / "10-arc-ledger.md"
            candidate_arc.write_text(
                candidate_arc.read_text(encoding="utf-8").replace(
                    "- Actual progress: NOT STARTED",
                    "- Actual progress: IN PROGRESS",
                ),
                encoding="utf-8",
            )
            self.assertEqual(
                validator.candidate_route_authority_issues(candidate, (2, 2)), []
            )
            candidate_arc.write_bytes(
                (live / "data" / "10-arc-ledger.md").read_bytes()
            )
            candidate_arc.write_text(
                "- Actual progress: APPROVED BY candidate\n"
                + candidate_arc.read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            self.assertIn(
                "candidate_arc_authority_file_mismatch_live",
                validator.candidate_route_authority_issues(candidate),
            )
            candidate_arc.write_bytes(
                (live / "data" / "10-arc-ledger.md").read_bytes()
            )
            candidate_arc.write_text(
                candidate_arc.read_text(encoding="utf-8").replace(
                    "- Actual progress: NOT STARTED",
                    "- Actual progress: APPROVED BY candidate",
                ),
                encoding="utf-8",
            )
            self.assertIn(
                "candidate_mutable_arc_field_claims_authority:A001:Actual progress",
                validator.candidate_route_authority_issues(candidate, (2, 2)),
            )
            candidate_arc.write_bytes(
                (live / "data" / "10-arc-ledger.md").read_bytes()
            )
            candidate_arc.write_text(
                candidate_arc.read_text(encoding="utf-8").replace(
                    "authority=USER", "authority=DELEGATED-WITHIN-OUTLINE"
                ),
                encoding="utf-8",
            )
            self.assertTrue(
                any(
                    issue.startswith("candidate_arc_authority_mismatch_live:A001")
                    for issue in validator.candidate_live_anchor_issues(
                        candidate,
                        numbers=[1, 2],
                        candidate_scope=(2, 2),
                        candidate_waterline_text=waterline,
                        promotion_ready=False,
                        adoption_cutoff=2,
                    )[0]
                )
            )
            candidate_arc.write_bytes(
                (live / "data" / "10-arc-ledger.md").read_bytes()
            )
            candidate_arc.write_text(
                candidate_arc.read_text(encoding="utf-8")
                + "- Author-approved outcome: candidate-only authority\n",
                encoding="utf-8",
            )
            self.assertIn(
                "candidate_arc_authority_mismatch_live:A001",
                validator.candidate_route_authority_issues(candidate),
            )
            candidate_arc.write_bytes(
                (live / "data" / "10-arc-ledger.md").read_bytes()
            )
            for project in (live, candidate):
                (project / "briefs").mkdir(exist_ok=True)
                (project / "briefs" / "A001-route-comparison.md").write_text(
                    "approved route bytes\n", encoding="utf-8"
                )
            self.assertEqual(
                validator.candidate_route_authority_issues(candidate), []
            )
            self.assertIn(
                "candidate_live_base_waterline_anchor_mismatch",
                validator.candidate_live_anchor_issues(
                    candidate,
                    numbers=[1, 2],
                    candidate_scope=(2, 2),
                    candidate_waterline_text=waterline,
                    promotion_ready=False,
                    adoption_cutoff=2,
                )[0],
            )
            write_live_base_anchor(
                candidate, live / "data" / "08-archive-waterline.md"
            )
            (candidate / "briefs" / "A001-route-comparison.md").write_text(
                "candidate rewrote the approved route\n", encoding="utf-8"
            )
            self.assertIn(
                "candidate_route_artifact_mismatch_live:A001-route-comparison.md",
                validator.candidate_route_authority_issues(candidate),
            )
            (candidate / "briefs" / "A001-route-comparison.md").write_bytes(
                (live / "briefs" / "A001-route-comparison.md").read_bytes()
            )

            candidate_rules = candidate / "data" / "00-project-rules.md"
            candidate_rules.write_text(
                "current_direction_scope: C001-C003\n"
                "archive_mode: automatic-when-explicitly-authorized\n",
                encoding="utf-8",
            )
            self.assertIn(
                "candidate_project_rules_mismatch_live",
                validator.candidate_live_anchor_issues(
                    candidate,
                    numbers=[1, 2],
                    candidate_scope=(2, 2),
                    candidate_waterline_text=waterline,
                    promotion_ready=False,
                    adoption_cutoff=2,
                )[0],
            )
            candidate_rules.write_bytes(
                (live / "data" / "00-project-rules.md").read_bytes()
            )
            candidate_contract = candidate / "data" / "09-narrative-contract.md"
            candidate_contract.write_text(
                "candidate attempted contract rewrite\n", encoding="utf-8"
            )
            self.assertIn(
                "candidate_narrative_contract_mismatch_live",
                validator.candidate_live_anchor_issues(
                    candidate,
                    numbers=[1, 2],
                    candidate_scope=(2, 2),
                    candidate_waterline_text=waterline,
                    promotion_ready=False,
                    adoption_cutoff=2,
                )[0],
            )
            candidate_contract.write_bytes(
                (live / "data" / "09-narrative-contract.md").read_bytes()
            )

            for project in (live, candidate):
                (project / "briefs").mkdir(exist_ok=True)
                (project / "briefs" / "C001-execution-brief.md").write_text(
                    "historical current brief\n", encoding="utf-8"
                )

            self.assertFalse(
                any(
                    issue.startswith("candidate_out_of_scope_artifact_")
                    for issue in validator.candidate_live_anchor_issues(
                        candidate,
                        numbers=[1, 2],
                        candidate_scope=(2, 2),
                        candidate_waterline_text=waterline,
                        promotion_ready=False,
                        adoption_cutoff=2,
                    )[0]
                )
            )
            (candidate / "briefs" / "C001-execution-brief.md").write_text(
                "candidate changed old brief\n", encoding="utf-8"
            )
            self.assertIn(
                "candidate_out_of_scope_artifact_mismatch:briefs/C001-execution-brief.md",
                validator.candidate_live_anchor_issues(
                    candidate,
                    numbers=[1, 2],
                    candidate_scope=(2, 2),
                    candidate_waterline_text=waterline,
                    promotion_ready=False,
                    adoption_cutoff=2,
                )[0],
            )
            self.assertIn(
                "candidate_out_of_scope_artifact_mismatch:briefs/C001-execution-brief.md",
                validator.candidate_live_anchor_issues(
                    candidate,
                    numbers=[1, 2],
                    candidate_scope=(1, 2),
                    candidate_waterline_text=waterline,
                    promotion_ready=False,
                    adoption_cutoff=2,
                )[0],
            )
            (candidate / "briefs" / "C001-execution-brief.md").write_bytes(
                (live / "briefs" / "C001-execution-brief.md").read_bytes()
            )

            narrow_rules = (
                "current_direction_scope: C001-C001\n"
                "archive_mode: explicit-approval\n"
            )
            for project in (live, candidate):
                (project / "data" / "00-project-rules.md").write_text(
                    narrow_rules, encoding="utf-8"
                )
            self.assertIn(
                "candidate_scope_outside_live_current_direction_scope",
                validator.candidate_live_anchor_issues(
                    candidate,
                    numbers=[1, 2],
                    candidate_scope=(2, 2),
                    candidate_waterline_text=waterline,
                    promotion_ready=False,
                    adoption_cutoff=2,
                )[0],
            )
            restored_rules = (
                "current_direction_scope: C001-C002\n"
                "archive_mode: explicit-approval\n"
            )
            for project in (live, candidate):
                (project / "data" / "00-project-rules.md").write_text(
                    restored_rules, encoding="utf-8"
                )

            forbidden_staging = candidate / "staging" / "promotion.lock"
            forbidden_staging.write_text("txn-1\n", encoding="utf-8")
            self.assertIn(
                "candidate_local_staging_entry_forbidden:promotion.lock",
                validator.candidate_live_anchor_issues(
                    candidate,
                    numbers=[1, 2],
                    candidate_scope=(2, 2),
                    candidate_waterline_text=waterline,
                    promotion_ready=False,
                    adoption_cutoff=2,
                )[0],
            )
            forbidden_staging.unlink()

            live_waterline_path = live / "data" / "08-archive-waterline.md"
            live_waterline_path.write_text(
                waterline + "external_drift: YES\n", encoding="utf-8"
            )
            for promotion_ready in (False, True):
                drifted = validator.candidate_live_anchor_issues(
                    candidate,
                    numbers=[1, 2],
                    candidate_scope=(2, 2),
                    candidate_waterline_text=waterline,
                    promotion_ready=promotion_ready,
                    adoption_cutoff=2,
                )[0]
                self.assertIn(
                    "candidate_live_base_waterline_anchor_mismatch", drifted
                )
            live_waterline_path.write_text(waterline, encoding="utf-8")

            candidate_chapter.write_text("tampered outside scope\n", encoding="utf-8")
            (candidate / "manifest" / "chapter-hashes.sha256").write_text(
                f"{validator.sha256(candidate_chapter)}  chapters/C001.md\n"
                f"{validator.sha256(appended)}  chapters/C002.md\n",
                encoding="utf-8",
            )
            tampered = validator.candidate_live_anchor_issues(
                candidate,
                numbers=[1, 2],
                candidate_scope=(2, 2),
                candidate_waterline_text=waterline,
                promotion_ready=False,
                adoption_cutoff=2,
            )[0]
            self.assertIn("candidate_scope_outside_canon_changed:C001", tampered)
            self.assertIn("candidate_scope_outside_manifest_changed:C001", tampered)

    def test_candidate_cannot_mutate_nonintersecting_arc_state(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            live = Path(temporary)
            candidate = live / "staging" / "current-candidate"
            for project in (live, candidate):
                (project / "data").mkdir(parents=True)
            ledger = (
                "## A001 — Current arc\n"
                "- Planned range: C001-C003\n"
                "- Actual progress: NOT STARTED\n\n"
                "## A002 — Later arc\n"
                "- Planned range: C010-C012\n"
                "- Actual progress: NOT STARTED\n"
            )
            (live / "data" / "10-arc-ledger.md").write_text(
                ledger, encoding="utf-8"
            )
            (candidate / "data" / "10-arc-ledger.md").write_text(
                ledger.replace(
                    "## A002 — Later arc\n- Planned range: C010-C012\n"
                    "- Actual progress: NOT STARTED",
                    "## A002 — Later arc\n- Planned range: C010-C012\n"
                    "- Actual progress: IN PROGRESS",
                ),
                encoding="utf-8",
            )
            issues = validator.candidate_route_authority_issues(
                candidate, (2, 2)
            )
            self.assertIn("candidate_arc_authority_mismatch_live:A002", issues)

    def test_candidate_replacement_is_transient_before_approval_and_recorded_after(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            live = Path(temporary)
            candidate = live / "staging" / "current-candidate"
            for project in (live, candidate):
                (project / "chapters").mkdir(parents=True, exist_ok=True)
                (project / "data").mkdir(parents=True, exist_ok=True)
                (project / "manifest").mkdir(parents=True, exist_ok=True)
                (project / "data" / "00-project-rules.md").write_text(
                    "current_direction_scope: C001-C002\n"
                    "archive_mode: explicit-approval\n",
                    encoding="utf-8",
                )
                (project / "data" / "01-master-outline.md").write_text(
                    "approved fixed outcome\n", encoding="utf-8"
                )
                (project / "data" / "09-narrative-contract.md").write_text(
                    "approved stable contract\n", encoding="utf-8"
                )
            write_shared_candidate_arc_authority(
                live, candidate, planned_range="C001-C001"
            )
            old = live / "chapters" / "C001.md"
            new = candidate / "chapters" / "C001.md"
            old.write_text("old canonical bytes\n", encoding="utf-8")
            new.write_text("approved replacement bytes\n", encoding="utf-8")
            baseline = (
                "reader-pull=forward-migration@C002 | "
                "narrative-execution=forward-migration@C002 | "
                "recorded-on=2026-09-03"
            )
            live_waterline = f"""verified_through: C001
canon_approval_scope: C001-C001
canon_approval_recorded_on: 2026-09-03
workflow_gate_baseline: {baseline}
current_workflow_adopted_chapters: NONE
"""
            (live / "data" / "08-archive-waterline.md").write_text(
                live_waterline, encoding="utf-8"
            )
            (candidate / "data" / "08-archive-waterline.md").write_text(
                live_waterline, encoding="utf-8"
            )
            write_live_base_anchor(
                candidate, live / "data" / "08-archive-waterline.md"
            )
            (live / "manifest" / "chapter-hashes.sha256").write_text(
                f"{validator.sha256(old)}  chapters/C001.md\n", encoding="utf-8"
            )
            (candidate / "manifest" / "chapter-hashes.sha256").write_text(
                f"{validator.sha256(new)}  chapters/C001.md\n", encoding="utf-8"
            )
            missing_history = validator.candidate_live_anchor_issues(
                candidate,
                numbers=[1],
                candidate_scope=(1, 1),
                candidate_waterline_text=live_waterline,
                promotion_ready=False,
                adoption_cutoff=2,
            )[0]
            self.assertIn(
                "candidate_replacement_base_history_missing_or_stale:C001",
                missing_history,
            )
            history = candidate / "chapters" / "history" / "replace-001" / "C001.md"
            history.parent.mkdir(parents=True)
            history.write_bytes(old.read_bytes())
            preapproval = validator.candidate_live_anchor_issues(
                candidate,
                numbers=[1],
                candidate_scope=(1, 1),
                candidate_waterline_text=live_waterline,
                promotion_ready=False,
                adoption_cutoff=2,
            )
            self.assertEqual(preapproval, ([], 1, set(), {1}, {1}))

            promotion = live_waterline.replace(
                "current_workflow_adopted_chapters: NONE",
                "current_workflow_adopted_chapters: C001",
            ) + (
                "approved_replacement: C001"
                f" | old={validator.sha256(old)}"
                f" | new={validator.sha256(new)}"
                " | history=chapters/history/replace-001/C001.md"
                f"@{validator.sha256(old)}"
                " | scope=C001-C001 | authority=USER"
                " | approved-on=2026-09-03\n"
            )
            (candidate / "data" / "08-archive-waterline.md").write_text(
                promotion, encoding="utf-8"
            )
            self.assertEqual(
                validator.candidate_live_anchor_issues(
                    candidate,
                    numbers=[1],
                    candidate_scope=(1, 1),
                    candidate_waterline_text=promotion,
                    promotion_ready=True,
                    adoption_cutoff=2,
                ),
                ([], 1, {1}, {1}, {1}),
            )

            same_hash_record = promotion.replace(
                f"new={validator.sha256(new)}", f"new={validator.sha256(old)}"
            )
            self.assertTrue(
                validator.parse_replacement_records(same_hash_record)[1]
            )

    def test_candidate_history_sources_require_live_provenance_or_exact_replacement_base(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            live = Path(temporary)
            candidate = live / "staging" / "current-candidate"
            for project in (live, candidate):
                for directory in ("chapters", "data", "briefs", "reviews"):
                    (project / directory).mkdir(parents=True, exist_ok=True)
                (project / "data" / "00-project-rules.md").write_text(
                    "current_direction_scope: C001-C002\n"
                    "archive_mode: explicit-approval\n",
                    encoding="utf-8",
                )
                (project / "data" / "01-master-outline.md").write_text(
                    "approved fixed outcome\n", encoding="utf-8"
                )
                (project / "data" / "09-narrative-contract.md").write_text(
                    "approved stable contract\n", encoding="utf-8"
                )
            write_shared_candidate_arc_authority(live, candidate)
            waterline = """verified_through: C001
canon_approval_scope: C001-C001
canon_approval_recorded_on: 2026-09-03
workflow_gate_baseline: reader-pull=forward-migration@C002 | narrative-execution=forward-migration@C002 | recorded-on=2026-09-03
current_workflow_adopted_chapters: NONE
"""
            live_waterline = live / "data" / "08-archive-waterline.md"
            live_waterline.write_text(waterline, encoding="utf-8")
            (candidate / "data" / "08-archive-waterline.md").write_text(
                waterline, encoding="utf-8"
            )
            anchor = write_live_base_anchor(candidate, live_waterline)
            approval_surface = anchor.read_text(encoding="ascii").splitlines()[1].split()[0]

            old = live / "chapters" / "C001.md"
            current = candidate / "chapters" / "C001.md"
            old.write_text("old live chapter\n", encoding="utf-8")
            current.write_text("candidate replacement\n", encoding="utf-8")
            history = candidate / "chapters" / "history" / "replace-001" / "C001.md"
            history.parent.mkdir(parents=True)
            history.write_text("candidate-invented history\n", encoding="utf-8")

            def write_brief(source_path: Path) -> tuple[list[str], str]:
                binding = (
                    f"{source_path.relative_to(candidate).as_posix()}@"
                    f"{validator.sha256(source_path)}"
                )
                text = execution_brief_text(digest="0" * 64).replace(
                    "NONE—no serial candidate approval snapshot", approval_surface
                ).replace("NONE—no eligible prior prose", binding)
                brief = candidate / "briefs" / "C001-execution-brief.md"
                brief.write_text(text, encoding="utf-8")
                issues, digest = validator.execution_brief_issues(
                    candidate,
                    chapter_number=1,
                    candidate_writer_numbers={1},
                    candidate_scope=(1, 1),
                    candidate_replacement_numbers={1},
                )
                assert digest is not None
                brief.write_text(
                    text.replace("0" * 64, digest, 1), encoding="utf-8"
                )
                return (
                    validator.execution_brief_issues(
                        candidate,
                        chapter_number=1,
                        candidate_writer_numbers={1},
                        candidate_scope=(1, 1),
                        candidate_replacement_numbers={1},
                    )[0],
                    digest,
                )

            forged_issues, _ = write_brief(history)
            self.assertIn(
                "execution_brief_C001_authorized_sources_history_not_qualified:"
                "chapters/history/replace-001/C001.md",
                forged_issues,
            )

            history.write_bytes(old.read_bytes())
            self.assertIn(
                "test_history_not_qualified:chapters/history/replace-001/C001.md",
                validator.candidate_history_source_issues(
                    candidate,
                    [
                        (
                            "chapters/history/replace-001/C001.md",
                            validator.sha256(history),
                        )
                    ],
                    candidate_scope=(2, 2),
                    candidate_replacement_numbers={1},
                    issue_prefix="test",
                ),
            )
            qualified_issues, writer_digest = write_brief(history)
            self.assertFalse(
                any("authorized_sources_history_" in issue for issue in qualified_issues)
            )

            current_hash = validator.sha256(current)
            history_binding = (
                f"chapters/history/replace-001/C001.md@{validator.sha256(history)}"
            )
            cold = candidate / "reviews" / "C001-reader-pull.md"
            cold.write_bytes(
                blind_report(
                    text_hash=current_hash,
                    writer_hash=writer_digest,
                    source_binding=(
                        f"chapters/C001.md@{current_hash}; {history_binding}"
                    ),
                )
            )
            self.assertFalse(
                any(
                    "prose_sources_history_" in issue
                    for issue in validator.strict_reader_pull_report_issues(
                        cold,
                        "C001",
                        "SUFFICIENT_PULL",
                        current,
                        candidate_scope=(1, 1),
                        candidate_replacement_numbers={1},
                    )
                )
            )

            unrelated = (
                candidate / "chapters" / "history" / "invented" / "C001.md"
            )
            unrelated.parent.mkdir(parents=True)
            unrelated.write_text("unapproved context\n", encoding="utf-8")
            unrelated_binding = (
                f"chapters/history/invented/C001.md@{validator.sha256(unrelated)}"
            )
            cold.write_bytes(
                blind_report(
                    text_hash=current_hash,
                    writer_hash=writer_digest,
                    source_binding=(
                        f"chapters/C001.md@{current_hash}; {unrelated_binding}"
                    ),
                )
            )
            self.assertIn(
                "cold_C001_prose_sources_history_not_qualified:"
                "chapters/history/invented/C001.md",
                validator.strict_reader_pull_report_issues(
                    cold,
                    "C001",
                    "SUFFICIENT_PULL",
                    current,
                    candidate_scope=(1, 1),
                    candidate_replacement_numbers={1},
                ),
            )

            live_existing = live / "chapters" / "history" / "approved-old" / "C001.md"
            candidate_existing = (
                candidate / "chapters" / "history" / "approved-old" / "C001.md"
            )
            live_existing.parent.mkdir(parents=True)
            candidate_existing.parent.mkdir(parents=True)
            live_existing.write_text("pre-existing history\n", encoding="utf-8")
            candidate_existing.write_bytes(live_existing.read_bytes())
            self.assertEqual(
                validator.candidate_history_source_issues(
                    candidate,
                    [
                        (
                            "chapters/history/approved-old/C001.md",
                            validator.sha256(candidate_existing),
                        )
                    ],
                    candidate_scope=(1, 1),
                    candidate_replacement_numbers=set(),
                    issue_prefix="test",
                ),
                [],
            )
            candidate_existing.write_text(
                "candidate changed old history\n", encoding="utf-8"
            )
            self.assertIn(
                "test_history_mismatch_live:"
                "chapters/history/approved-old/C001.md",
                validator.candidate_history_source_issues(
                    candidate,
                    [
                        (
                            "chapters/history/approved-old/C001.md",
                            validator.sha256(candidate_existing),
                        )
                    ],
                    candidate_scope=(1, 1),
                    candidate_replacement_numbers=set(),
                    issue_prefix="test",
                ),
            )

    def test_transaction_control_envelope_and_recovery_gate(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            transactions = root / "staging" / "transactions"
            terminal = transactions / "old-transaction"
            terminal.mkdir(parents=True)
            (terminal / "journal.json").write_text(
                json.dumps(
                    {"transaction_id": "old-transaction", "state": "COMMITTED"}
                ),
                encoding="utf-8",
            )
            self.assertEqual(validator.transaction_state_issues(root), [])

            lock = root / "staging" / "promotion.lock"
            lock.write_text("old-transaction\n", encoding="utf-8")
            self.assertIn(
                "transaction_lock_without_active_journal:old-transaction",
                validator.transaction_state_issues(root),
            )

            lock.write_text("active-transaction\n", encoding="utf-8")
            active = transactions / "active-transaction"
            active.mkdir()
            (active / "journal.json").write_text(
                json.dumps(
                    {"transaction_id": "active-transaction", "state": "PREPARED"}
                ),
                encoding="utf-8",
            )
            self.assertIn(
                "transaction_active:active-transaction",
                validator.transaction_state_issues(root),
            )
            self.assertEqual(
                validator.transaction_state_issues(
                    root, recovery_id="active-transaction"
                ),
                [],
            )
            self.assertIn(
                "transaction_recovery_id_mismatch:wrong-id:active-transaction",
                validator.transaction_state_issues(root, recovery_id="wrong-id"),
            )

            second = transactions / "second-active"
            second.mkdir()
            (second / "journal.json").write_text(
                json.dumps(
                    {"transaction_id": "second-active", "state": "COMMITTING"}
                ),
                encoding="utf-8",
            )
            self.assertIn(
                "multiple_active_transaction_journals",
                validator.transaction_state_issues(
                    root, recovery_id="active-transaction"
                ),
            )
            (second / "journal.json").write_text("not-json", encoding="utf-8")
            self.assertIn(
                "transaction_journal_malformed:second-active",
                validator.transaction_state_issues(
                    root, recovery_id="active-transaction"
                ),
            )

            lock.unlink()
            self.assertIn(
                "transaction_nonterminal_journal_without_lock:active-transaction",
                validator.transaction_state_issues(root),
            )

    def test_main_transaction_preflight_checks_normal_and_candidate_live_root(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            live = Path(temporary) / "project"
            active = live / "staging" / "transactions" / "txn-1"
            active.mkdir(parents=True)
            (live / "staging" / "promotion.lock").write_text(
                "txn-1\n", encoding="utf-8"
            )
            (active / "journal.json").write_text(
                json.dumps({"transaction_id": "txn-1", "state": "PREPARED"}),
                encoding="utf-8",
            )
            normal = subprocess.run(
                [sys.executable, str(SCRIPT), str(live)],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertIn("transaction_active:txn-1", json.loads(normal.stdout)["blockers"])

            candidate = live / "staging" / "current-candidate"
            candidate.mkdir()
            unscoped_candidate = subprocess.run(
                [sys.executable, str(SCRIPT), str(candidate)],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertIn(
                "reserved_candidate_requires_candidate_scope",
                json.loads(unscoped_candidate.stdout)["blockers"],
            )
            staged = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    str(candidate),
                    "--candidate-scope",
                    "C001-C001",
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertIn("transaction_active:txn-1", json.loads(staged.stdout)["blockers"])

            staged_recovery = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    str(candidate),
                    "--candidate-scope",
                    "C001-C001",
                    "--transaction-recovery-id",
                    "txn-1",
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertIn(
                "candidate_transaction_recovery_forbidden",
                json.loads(staged_recovery.stdout)["blockers"],
            )

            recovery = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    str(live),
                    "--transaction-recovery-id",
                    "txn-1",
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertNotIn(
                "transaction_active:txn-1", json.loads(recovery.stdout)["blockers"]
            )

    def test_bad_utf8_is_a_structured_blocker_and_original_upload_is_exempt(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "project"
            (root / "data").mkdir(parents=True)
            (root / "data" / "bad.md").write_bytes(b"\xff\xfe")
            completed = subprocess.run(
                [sys.executable, str(SCRIPT), str(root)],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(completed.returncode, 1)
            payload = json.loads(completed.stdout)
            self.assertIn("project_text_not_utf8:data/bad.md", payload["blockers"])
            self.assertNotIn("Traceback", completed.stderr)

            (root / "data" / "bad.md").unlink()
            (root / "source").mkdir()
            (root / "source" / "original-manuscript.txt").write_bytes(b"\xff\xfe")
            self.assertEqual(validator.project_text_preflight_issues(root), [])

            outside = Path(temporary) / "outside.md"
            outside.write_text("outside\n", encoding="utf-8")
            (root / "data" / "link.md").symlink_to(outside)
            self.assertIn(
                "project_text_path_outside_project:data/link.md",
                validator.project_text_preflight_issues(root),
            )

            (root / "source" / "original-manuscript.txt").unlink()
            (root / "source" / "original-manuscript.txt").symlink_to(outside)
            self.assertIn(
                "project_text_path_outside_project:source/original-manuscript.txt",
                validator.project_text_preflight_issues(root),
            )
            (root / "source" / "original-manuscript.txt").unlink()
            dangling_target = Path(temporary) / "missing-original.txt"
            (root / "source" / "original-manuscript.txt").symlink_to(
                dangling_target
            )
            self.assertIn(
                "project_text_dangling_symlink:source/original-manuscript.txt",
                validator.project_text_preflight_issues(root),
            )

            escaped = Path(temporary) / "escaped-data"
            escaped.mkdir()
            required_root = Path(temporary) / "required-project"
            required_root.mkdir()
            (required_root / "data").symlink_to(escaped, target_is_directory=True)
            self.assertIn(
                "required_path_outside_project:directory:data",
                validator.required_path_containment_issues(required_root),
            )

    def test_authoritative_surfaces_reject_internal_staging_symlinks(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "project"
            staged = root / "staging" / "current-candidate"
            for relative in ("chapters", "data", "source"):
                (staged / relative).mkdir(parents=True, exist_ok=True)
            (root / "chapters").mkdir()
            (root / "data").mkdir()
            staged_chapter = staged / "chapters" / "C001.md"
            staged_rule = staged / "data" / "00-project-rules.md"
            staged_chapter.write_text("unapproved prose\n", encoding="utf-8")
            staged_rule.write_text("unapproved rules\n", encoding="utf-8")
            (root / "chapters" / "C001.md").symlink_to(staged_chapter)
            (root / "data" / "00-project-rules.md").symlink_to(staged_rule)
            (root / "source").symlink_to(
                staged / "source", target_is_directory=True
            )
            issues = validator.authoritative_symlink_issues(root)
            self.assertIn("authoritative_path_symlink:chapters/C001.md", issues)
            self.assertIn(
                "authoritative_path_symlink:data/00-project-rules.md", issues
            )
            self.assertIn("authoritative_path_symlink:source", issues)

            completed = subprocess.run(
                [sys.executable, str(SCRIPT), str(root)],
                check=False,
                capture_output=True,
                text=True,
            )
            blockers = json.loads(completed.stdout)["blockers"]
            self.assertIn("authoritative_path_symlink:chapters/C001.md", blockers)
            self.assertIn(
                "authoritative_path_symlink:data/00-project-rules.md", blockers
            )

            candidate = staged
            candidate_target = candidate / "staging" / "candidate-prose.md"
            candidate_target.parent.mkdir()
            candidate_target.write_text("candidate indirection\n", encoding="utf-8")
            (candidate / "chapters" / "C002.md").symlink_to(candidate_target)
            self.assertIn(
                "authoritative_path_symlink:chapters/C002.md",
                validator.authoritative_symlink_issues(candidate),
            )

    def test_delegated_arc_authority_is_range_and_date_bounded(self) -> None:
        rules = """direction_mode: delegated-within-outline
direction_delegation_scope: C001-C010
direction_delegation_date: 2026-09-01
current_direction_scope: C002-C009
current_direction_approved_on: 2026-09-02
"""
        approval = (
            "APPROVED — authority=DELEGATED-WITHIN-OUTLINE — "
            "approved-on=2026-09-03"
        )
        self.assertEqual(
            validator.delegated_arc_authority_issues(
                rules,
                planned_range=(2, 9),
                approval_value=approval,
                arc_id="A001",
            ),
            [],
        )
        wrong_mode = rules.replace(
            "direction_mode: delegated-within-outline",
            "direction_mode: approve-each-arc",
        )
        self.assertIn(
            "delegated_arc_requires_delegated_direction_mode:A001",
            validator.delegated_arc_authority_issues(
                wrong_mode,
                planned_range=(2, 9),
                approval_value=approval,
                arc_id="A001",
            ),
        )
        outside_and_early = approval.replace("2026-09-03", "2026-08-31")
        issues = validator.delegated_arc_authority_issues(
            rules,
            planned_range=(1, 10),
            approval_value=outside_and_early,
            arc_id="A001",
        )
        self.assertIn(
            "delegated_arc_current_direction_scope_does_not_cover_plan:A001",
            issues,
        )
        self.assertIn("delegated_arc_approval_predates_delegation:A001", issues)
        self.assertIn(
            "delegated_arc_approval_predates_current_direction:A001", issues
        )

    def test_replacement_authority_is_exact_and_archive_scoped(self) -> None:
        base = (
            "approved_replacement: C001 | old=" + "1" * 64
            + " | new=" + "2" * 64
            + " | history=chapters/history/r001/C001.md@" + "1" * 64
            + " | scope=C001-C001 | authority={authority}"
            + " | approved-on=2026-09-03\n"
        )
        for authority in (
            "USER",
            "AUTOMATIC-WITHIN-EXPLICIT-ARCHIVE-SCOPE",
        ):
            self.assertEqual(
                validator.parse_replacement_records(
                    base.format(authority=authority)
                )[1],
                [],
            )
        for authority in ("EDITOR", "DELEGATED-WITHIN-OUTLINE", "USER-JANE"):
            self.assertTrue(
                validator.parse_replacement_records(
                    base.format(authority=authority)
                )[1]
            )

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            rules = root / "data" / "00-project-rules.md"
            history = root / "chapters" / "history" / "r001" / "C001.md"
            current = root / "chapters" / "C001.md"
            rules.parent.mkdir(parents=True)
            history.parent.mkdir(parents=True)
            current.parent.mkdir(parents=True, exist_ok=True)
            history.write_text("old prose\n", encoding="utf-8")
            current.write_text("new prose\n", encoding="utf-8")
            rules.write_text(
                "archive_mode: automatic-when-explicitly-authorized\n"
                "automatic_archive_scope: C001-C001\n"
                "automatic_archive_authorized_on: 2026-09-01\n",
                encoding="utf-8",
            )
            automatic = (
                "approved_replacement: C001"
                f" | old={validator.sha256(history)}"
                f" | new={validator.sha256(current)}"
                " | history=chapters/history/r001/C001.md"
                f"@{validator.sha256(history)}"
                " | scope=C001-C001"
                " | authority=AUTOMATIC-WITHIN-EXPLICIT-ARCHIVE-SCOPE"
                " | approved-on=2026-09-03\n"
            )
            self.assertEqual(
                validator.replacement_record_issues(root, automatic), []
            )
            rules.write_text(
                "archive_mode: automatic-when-explicitly-authorized\n"
                "automatic_archive_scope: C001-C002\n"
                "automatic_archive_authorized_on: 2026-09-04\n",
                encoding="utf-8",
            )
            automatic_issues = validator.replacement_record_issues(
                root, automatic
            )
            self.assertIn(
                "approved_replacement_automatic_scope_mismatch:C001",
                automatic_issues,
            )
            self.assertIn(
                "approved_replacement_approval_predates_automatic_authority:C001",
                automatic_issues,
            )
    def test_dates_and_inactive_placeholders_are_strict(self) -> None:
        self.assertTrue(validator.valid_iso_date("2026-09-03"))
        self.assertFalse(validator.valid_iso_date("20260903"))
        self.assertFalse(validator.valid_iso_date("2026-W36-4"))
        self.assertFalse(validator.substantive_required("None—garbage"))
        for authority in ("USER", "DELEGATED-WITHIN-OUTLINE"):
            self.assertEqual(
                validator.approval_authority_issues(
                    "APPROVED — authority="
                    f"{authority} — approved-on=2026-09-03",
                    issue_prefix="approval",
                ),
                [],
            )
        self.assertIn(
            "approval_approval_authority_invalid",
            validator.approval_authority_issues(
                "APPROVED — authority=EDITOR — approved-on=2026-09-03",
                issue_prefix="approval",
            ),
        )
        self.assertIn(
            "approval_approval_date_invalid",
            validator.approval_authority_issues(
                "APPROVED — authority=USER — approved-on=2026-02-30",
                issue_prefix="approval",
            ),
        )


if __name__ == "__main__":
    unittest.main()
