#!/usr/bin/env python3
"""Validate a long-novel project without changing manuscript or project files."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import defaultdict
from datetime import date
from pathlib import Path


CHAPTER_RE = re.compile(
    r"^C(?P<number>(?:00[1-9]|0[1-9]\d|[1-9]\d{2,}))\.md$"
)
CHAPTER_ID_RE = re.compile(r"^C(?P<number>(?:00[1-9]|0[1-9]\d|[1-9]\d{2,}))$")
LEDGER_HEADING_RE = re.compile(
    r"(?m)^##\s+C(?P<number>(?:00[1-9]|0[1-9]\d|[1-9]\d{2,}))\b"
)
ARC_HEADING_RE = re.compile(r"(?m)^##\s+A(?P<number>(?:00[1-9]|0[1-9]\d|[1-9]\d{2,}))\b")
WATERLINE_RE = re.compile(
    r"verified_through:\s*C(?P<number>(?:000|00[1-9]|0[1-9]\d|[1-9]\d{2,}))\b",
    re.IGNORECASE,
)
HASH_RE = re.compile(r"^(?P<hash>[0-9a-f]{64})  (?P<path>[^\r\n]+)$")
COMPOSITION_MODE_RE = re.compile(
    r"(?im)^\s*(?:[-*]\s*)?composition_mode\s*:\s*(?P<mode>[a-z0-9_-]+)\s*$"
)
VALID_COMPOSITION_MODES = {"serial-canon", "provisional-manuscript"}
DIRECTION_MODE_RE = re.compile(
    r"(?im)^\s*(?:[-*]\s*)?direction_mode\s*:\s*(?P<mode>[a-z0-9_-]+)\s*$"
)
VALID_DIRECTION_MODES = {"approve-each-arc", "approve-major-change", "delegated-within-outline"}
ARCHIVE_MODE_RE = re.compile(
    r"(?im)^\s*(?:[-*]\s*)?archive_mode\s*:\s*(?P<mode>[a-z0-9_-]+)\s*$"
)
VALID_ARCHIVE_MODES = {"explicit-approval", "automatic-when-explicitly-authorized"}
FREEZE_SCOPE_RE = re.compile(
    r"(?im)^\s*(?:[-*]\s*)?freeze_scope\s*:\s*(?P<scope>[^\n#]+?)\s*$"
)
WORKING_APPROVAL_RE = re.compile(
    r"(?im)^\s*(?:[-*]\s*)?working_approval\s*:\s*(?P<meaning>[^\n#]+?)\s*$"
)
VALID_FREEZE_SCOPES = {"arc", "volume", "full-manuscript", "explicit-range"}
SOURCE_MODE_RE = re.compile(
    r"(?im)^\s*(?:[-*]\s*)?source_mode\s*:\s*(?P<mode>[a-z0-9_-]+)\s*$"
)
VALID_SOURCE_MODES = {"imported-manuscript", "born-digital"}
CONTRACT_STATUS_RE = re.compile(
    r"(?im)^\s*Status\s*:\s*`?(?P<status>APPROVED|PROPOSED|RECALIBRATION-REQUIRED)`?\s*$"
)
VERDICT_RE = re.compile(
    r"(?im)^\s*Verdict\s*:\s*`?(?P<verdict>PASS|REVISE|BLOCKED|AUTHOR_DECISION_REQUIRED|RECALIBRATE|STRONG_PULL|SUFFICIENT_PULL|WEAK_PULL)`?\s*$"
)
TEXT_HASH_RE = re.compile(
    r"(?im)^\s*(?:[-*]\s*)?Text SHA-256\s*:\s*`?(?P<hash>[0-9a-fA-F]{64})`?\s*$"
)
BLIND_HASH_RE = re.compile(
    r"(?im)^\s*(?:[-*]\s*)?Blind-pass SHA-256\s*:\s*`?(?P<hash>[0-9a-fA-F]{64})`?\s*$"
)
WRITER_INPUT_HASH_RE = re.compile(
    r"(?im)^\s*(?:[-*]\s*)?Writer-input snapshot SHA-256\s*:\s*"
    r"`?(?P<hash>[0-9a-fA-F]{64})`?\s*$"
)
CHAPTER_RANGE_RE = re.compile(
    r"C(?P<start>(?:00[1-9]|0[1-9]\d|[1-9]\d{2,}))\s*-\s*"
    r"C(?P<end>(?:00[1-9]|0[1-9]\d|[1-9]\d{2,}))",
    re.IGNORECASE,
)
EXPECTED_MODULES = {
    "Narrator-attention-silence expansion",
    "Voice matrix",
    "Social force field",
    "Persistent consequence ledger",
    "Genre-promise ledger",
    "Adaptive opposition state",
    "Repetition variation and semantic echo",
    "Life-source dossier",
}
VALID_MODULE_STATES = {"ACTIVE", "INACTIVE", "DEFERRED"}
VALID_READER_PULL_BASES = {
    "new-project",
    "forward-migration",
    "author-approved-retrospective",
}
VALID_NARRATIVE_EXECUTION_GATE_BASES = VALID_READER_PULL_BASES
WORKFLOW_GATE_BASELINE_RE = re.compile(
    r"^reader-pull=(?P<reader_basis>new-project|forward-migration|author-approved-retrospective)"
    r"@C(?P<reader_chapter>00[1-9]|0[1-9]\d|[1-9]\d{2,})\s*\|\s*"
    r"narrative-execution=(?P<narrative_basis>new-project|forward-migration|author-approved-retrospective)"
    r"@C(?P<narrative_chapter>00[1-9]|0[1-9]\d|[1-9]\d{2,})\s*\|\s*"
    r"recorded-on=(?P<recorded_on>\d{4}-\d{2}-\d{2})$",
    re.IGNORECASE,
)
EVIDENCE_BINDING_RE = re.compile(
    r"(?P<path>[A-Za-z0-9_./-]+)@(?P<hash>[0-9a-f]{64})"
)
APPROVED_REPLACEMENT_RE = re.compile(
    r"^C(?P<chapter>\d{3,}) \| old=(?P<old>[0-9a-f]{64})"
    r" \| new=(?P<new>[0-9a-f]{64})"
    r" \| history=(?P<history>chapters/history/[A-Za-z0-9._-]+/C\d{3,}\.md)"
    r"@(?P<history_hash>[0-9a-f]{64})"
    r" \| scope=(?P<scope>C\d{3,}-C\d{3,})"
    r" \| authority=(?P<authority>[^|\r\n]+?)"
    r" \| approved-on=(?P<approved_on>\d{4}-\d{2}-\d{2})$"
)
TRANSACTION_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
TRANSACTION_ACTIVE_STATES = {"PREPARED", "COMMITTING"}
TRANSACTION_TERMINAL_STATES = {"COMMITTED", "ROLLED_BACK"}
REPLACEMENT_AUTHORITIES = {
    "USER",
    "AUTOMATIC-WITHIN-EXPLICIT-ARCHIVE-SCOPE",
}
WRITER_INPUT_SEPARATOR = b"\n--WRITER-INPUT-C--\n"
DRAFT_VERSION_HASH_RE = re.compile(
    r"^v(?P<version>[1-9]\d*)\s+(?P<hash>[0-9a-f]{64})$",
    re.IGNORECASE,
)
RULE_SINGLETON_FIELDS = (
    "source_mode",
    "composition_mode",
    "direction_mode",
    "current_direction_scope",
    "current_direction_approved_on",
    "direction_delegation_scope",
    "direction_delegation_date",
    "archive_mode",
    "automatic_archive_scope",
    "automatic_archive_authorized_on",
    "authorized_draft_range",
    "provisional_authorized_on",
    "freeze_scope",
    "working_approval",
    "working_review_cadence",
    "reader_pull_review_effective_from",
    "reader_pull_review_basis",
    "reader_pull_retrospective_approved_on",
    "narrative_execution_gate_effective_from",
    "narrative_execution_gate_basis",
    "narrative_execution_retrospective_approved_on",
    "continuity_audit_interval",
)

REQUIRED_DIRS = ("source", "chapters", "data", "manifest", "briefs", "reviews", "staging")
AUTHORITATIVE_SURFACE_DIRS = (
    "source",
    "chapters",
    "data",
    "manifest",
    "briefs",
    "reviews",
    "drafts",
)
REQUIRED_DATA_FILES = (
    "00-project-rules.md",
    "01-master-outline.md",
    "02-character-canon.md",
    "03-timeline-locations.md",
    "04-chapter-ledger.md",
    "05-foreshadowing-tracker.md",
    "06-current-state.md",
    "07-continuity-decisions.md",
    "08-archive-waterline.md",
    "09-narrative-contract.md",
    "10-arc-ledger.md",
    "11-narrative-pattern-ledger.md",
)
NAVIGATION_FILENAME = "00_项目导航.md"
DEEP_SOLUTION_PARTS = (
    "problem definer",
    "evidence control",
    "uncertainty handling",
    "decisive strategy",
    "concession or exclusion",
    "cost bearer",
    "compensating reward",
    "ratified value",
    "persistent residue",
)
CHARACTER_PRESSURE_PARTS = (
    "present self-explanation or justified inactive value",
    "protected self-image or relationship mask",
    "tactic or consequential non-action",
)
SURFACE_NARRATIVE_PARTS = (
    "pressure or inertia",
    "interaction",
    "turn, accumulation, contrast, or contribution",
    "consequence",
    "ending function",
)
READER_RETURN_PARTS = (
    "achieved return",
    "payoff, reframe, or protected experience",
    "renewed expectation or approved complete cadence",
    "attention counterevidence",
)
CARRYOVER_PROMISE_PARTS = (
    "persistent consequence",
    "relationship, ensemble, institution, or world movement",
    "promise coupling or approved topology-specific relation",
)
BLIND_BLOCK_FIELDS = (
    "Object of care, fascination, worry, desire, judgment, or immersion:",
    "Specific forward question or desired experience:",
    "Credible uncertainty or openness:",
    "Local payoff, reframe, or protected experience:",
    "Renewal beyond another task:",
    "Attention drag and counterevidence:",
    "If the visible next task were completed without complication, what would still matter:",
    "Continuation belongs primarily to:",
)
CONTINUATION_OWNERS = {
    "PERSON",
    "RELATIONSHIP",
    "GROUP",
    "PLACE_OR_WORLD",
    "QUESTION",
    "VOICE_OR_FORM",
    "EXPERIENCE",
    "UNFINISHED_PROCESS",
    "OTHER",
}
COLD_WITHHELD_SOURCES = (
    "writer reasoning; drama card; route-selection rationale; complete character "
    "diagnosis; intended effect; attraction contract; advisory profile; prior review "
    "conclusions"
)
NARRATIVE_CONTRACT_FIELDS = (
    (
        "composition_authority",
        ("composition_authority:", "Composition mode and source:", "创作模式与授权来源:"),
    ),
    (
        "current_direction_scope",
        (
            "current_direction_scope:",
            "Current direction scope mirrored from project rules:",
            "当前方向范围（镜像项目规则）:",
        ),
    ),
    (
        "current_direction_approved_on",
        (
            "current_direction_approved_on:",
            "Current direction approved on mirrored from project rules:",
            "当前方向批准日期（镜像项目规则）:",
        ),
    ),
    (
        "evidence_and_review",
        ("evidence_and_review:", "Evidence and last reviewed:", "证据与最近审核:"),
    ),
    ("story_promise", ("story_promise:", "Story promise:", "故事承诺:")),
    (
        "genre_promises",
        ("genre_promises:", "Genre promises:", "Genre promises, summarized:", "类型承诺:"),
    ),
    (
        "thematic_question",
        (
            "thematic_question:",
            "Core thematic question:",
            "Thematic question, when active:",
            "核心主题问题:",
        ),
    ),
    (
        "competing_answers",
        (
            "competing_answers:",
            "Main characters' competing answers:",
            "Competing answers, when active:",
            "主要人物的竞争答案:",
        ),
    ),
    (
        "reader_experience",
        (
            "reader_experience:",
            "Desired reader experience:",
            "Intended reader experience:",
            "目标阅读体验:",
        ),
    ),
    (
        "central_generative_dynamic",
        (
            "central_generative_question:",
            "Central generative question or governing dynamic:",
            "中心生成问题或支配动力:",
        ),
    ),
    (
        "story_engine_verdict",
        (
            "story_engine_verdict:",
            "Story-engine verdict:",
            "Story engine verdict:",
            "故事发动机结论:",
        ),
    ),
    (
        "story_engine_evidence",
        (
            "story_engine_evidence:",
            "Story-engine evidence:",
            "Story engine evidence:",
            "故事发动机证据:",
        ),
    ),
    (
        "story_engine_counterevidence",
        (
            "story_engine_counterevidence:",
            "Story-engine counterevidence or falsifier:",
            "Story engine counterevidence or falsifier:",
            "故事发动机反证或证伪条件:",
        ),
    ),
    (
        "reader_return_sources",
        (
            "reader_return_sources:",
            "Primary and secondary reader-return sources:",
            "主要与次要读者回返来源:",
        ),
    ),
    (
        "reader_object_of_care",
        (
            "reader_object_of_care:",
            "Current object of care, fascination, worry, desire, judgment, or immersion:",
            "读者当前关切、着迷、担忧、欲望、判断或沉浸对象:",
        ),
    ),
    (
        "reader_questions_by_scale",
        (
            "reader_questions_by_scale:",
            "Governing reader questions at whole-book, volume, and current-unit scales:",
            "全书、卷与当前单元的支配性读者问题:",
        ),
    ),
    (
        "renewable_reader_return",
        (
            "renewable_reader_return:",
            "Renewable uncertainty, tension, appetite, pattern, or experience:",
            "可再生的不确定性、张力、欲望、模式或体验:",
        ),
    ),
    (
        "payoff_renewal_logic",
        (
            "payoff_renewal_logic:",
            "Payoff ladder and renewal logic:",
            "回报阶梯与续生逻辑:",
        ),
    ),
    (
        "quiet_return_logic",
        (
            "quiet_return_logic:",
            "Quiet, comic, episodic, contemplative, tragic, or aesthetic return logic when active:",
            "安静、喜剧、单元、沉思、悲剧或审美回返逻辑:",
        ),
    ),
    (
        "attention_loss_risks",
        (
            "attention_loss_risks:",
            "Attention-loss risks and falsifying evidence:",
            "注意力流失风险与反证:",
        ),
    ),
    (
        "promise_interaction_logic",
        (
            "promise_interaction_logic:",
            "Promise interaction, contrast, convergence, relay, or deliberate parallelism:",
            "承诺的互动、对照、汇合、接力或有意并行:",
        ),
    ),
    ("organizing_form", ("organizing_form:", "Organizing form and scale:", "组织形式与尺度:")),
    (
        "continuity_carriers",
        ("continuity_carriers:", "Primary continuity carriers:", "主要连续性载体:"),
    ),
    ("causal_regime", ("causal_regime:", "Causal regime:", "因果机制:")),
    (
        "meaningful_change",
        ("meaningful_change:", "What counts as meaningful change here:", "本项目何谓有效变化:"),
    ),
    ("character_modes", ("character_modes:", "Character-mode palette:", "人物模式组合:")),
    (
        "recurrence_function",
        ("recurrence_function:", "Intended function of repetition:", "重复的预期功能:"),
    ),
    (
        "time_compression",
        (
            "time_compression:",
            "Time, compression, and expansion logic:",
            "时间压缩与展开逻辑:",
        ),
    ),
    (
        "authorial_stance",
        ("authorial_stance:", "Authorial stance and reader ethical position:", "作者立场与读者伦理位置:"),
    ),
    (
        "ethical_remainder",
        (
            "ethical_remainder:",
            "Ethical remainder that should not be neatly solved:",
            "Ethical remainder that should not be neatly solved, when active:",
            "伦理余项:",
        ),
    ),
    (
        "narrator_contract",
        (
            "narrator_contract:",
            "Teller, focalization, distance, and reliability:",
            "叙述者、聚焦、距离与可靠性:",
        ),
    ),
    (
        "attention_law",
        ("attention_law:", "What receives duration and specificity:", "注意力与展开法则:"),
    ),
    (
        "silence_and_inference",
        (
            "silence_and_inference:",
            "What is compressed, omitted, or left for inference:",
            "压缩、留白与读者推断边界:",
        ),
    ),
    (
        "commentary_irony",
        (
            "commentary_irony:",
            "Commentary and irony permissions:",
            "评论与反讽权限:",
        ),
    ),
    (
        "social_material_forces",
        ("social_material_forces:", "Social or material forces that are causal:", "社会与物质因果力:"),
    ),
    (
        "prose_poetics",
        ("prose_poetics:", "Prose poetics and voice range:", "语言诗学与声音范围:"),
    ),
    (
        "scene_value_hierarchy",
        ("scene_value_hierarchy:", "Scene-value hierarchy:", "场景价值层级:"),
    ),
    (
        "relationship_opposition",
        (
            "relationship_opposition:",
            "Relationship and opposition model:",
            "关系与对立模型:",
        ),
    ),
    (
        "ending_logic",
        (
            "ending_logic:",
            "Ending logic and authorized closure or ambiguity:",
            "结尾逻辑与允许的闭合或开放度:",
        ),
    ),
    (
        "review_routing",
        ("review_routing:", "Chapter-level tests that apply:", "适用的章节审核路由:"),
    ),
    (
        "intentional_exceptions",
        (
            "intentional_exceptions:",
            "Intentional exceptions to default review gates:",
            "有意审美例外:",
        ),
    ),
    (
        "tendencies_to_preserve",
        ("tendencies_to_preserve:", "Tendencies to preserve:", "应保留倾向:"),
    ),
    (
        "tendencies_to_avoid",
        ("tendencies_to_avoid:", "Tendencies to avoid:", "应避免倾向:"),
    ),
    (
        "scale_review_routing",
        (
            "scale_review_routing:",
            "Arc- or whole-work tests that apply:",
            "结构单元或全书审核路由:",
        ),
    ),
)
CONTRACT_REQUIRED_ACTIVE_KEYS = {
    "composition_authority",
    "current_direction_scope",
    "current_direction_approved_on",
    "evidence_and_review",
    "story_promise",
    "genre_promises",
    "reader_experience",
    "central_generative_dynamic",
    "story_engine_verdict",
    "story_engine_evidence",
    "story_engine_counterevidence",
    "reader_return_sources",
    "reader_object_of_care",
    "reader_questions_by_scale",
    "renewable_reader_return",
    "payoff_renewal_logic",
    "attention_loss_risks",
    "promise_interaction_logic",
}


def read_utf8(path: Path) -> str:
    """Decode a project text file with the validator's single UTF-8 policy."""
    return path.read_bytes().decode("utf-8")


def project_text_preflight_issues(root: Path) -> list[str]:
    """Reject unsafe or undecodable text artifacts before any project parsing."""
    issues: list[str] = []
    if not root.is_dir():
        return issues
    resolved_root = root.resolve()
    text_suffixes = {".md", ".txt", ".json", ".sha256"}
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if path.is_symlink() and not path.exists():
            issues.append(f"project_text_dangling_symlink:{relative.as_posix()}")
            continue
        resolved = path.resolve()
        try:
            resolved.relative_to(resolved_root)
        except ValueError:
            issues.append(f"project_text_path_outside_project:{relative.as_posix()}")
            continue
        if not path.is_file() or path.suffix.lower() not in text_suffixes:
            continue
        # A live project's staging tree is temporary and is validated separately.
        if relative.parts and relative.parts[0] == "staging":
            continue
        # Preserve an imported upload byte-for-byte; it need not be UTF-8.  This
        # exemption is deliberately after containment so a symlink cannot turn it
        # into an arbitrary out-of-project read.
        if (
            len(relative.parts) == 2
            and relative.parts[0] == "source"
            and relative.name.startswith("original-manuscript.")
        ):
            continue
        try:
            read_utf8(path)
        except UnicodeDecodeError:
            issues.append(f"project_text_not_utf8:{relative.as_posix()}")
    return issues


def required_path_containment_issues(root: Path) -> list[str]:
    """Reject required paths that only appear valid by escaping through symlinks."""
    issues: list[str] = []
    resolved_root = root.resolve()
    required: list[tuple[str, Path]] = [
        (f"directory:{name}", root / name) for name in REQUIRED_DIRS
    ]
    required.extend(
        (f"data_file:{name}", root / "data" / name)
        for name in REQUIRED_DATA_FILES
    )
    required.append((f"file:{NAVIGATION_FILENAME}", root / NAVIGATION_FILENAME))
    for label, path in required:
        if not path.exists() and not path.is_symlink():
            continue
        try:
            path.resolve().relative_to(resolved_root)
        except ValueError:
            issues.append(f"required_path_outside_project:{label}")
    return issues


def authoritative_symlink_issues(root: Path) -> list[str]:
    """Disallow symlinks anywhere on canonical or controlling working surfaces."""
    issues: list[str] = []
    navigation = root / NAVIGATION_FILENAME
    if navigation.is_symlink():
        issues.append(f"authoritative_path_symlink:{NAVIGATION_FILENAME}")
    for directory_name in AUTHORITATIVE_SURFACE_DIRS:
        directory = root / directory_name
        if directory.is_symlink():
            issues.append(f"authoritative_path_symlink:{directory_name}")
            continue
        if not directory.is_dir():
            continue
        for path in sorted(directory.rglob("*")):
            if path.is_symlink():
                issues.append(
                    "authoritative_path_symlink:"
                    + path.relative_to(root).as_posix()
                )
    return issues


def transaction_state_issues(
    root: Path, *, recovery_id: str | None = None
) -> list[str]:
    """Validate the lock/journal control envelope before reading project state."""
    issues: list[str] = []
    if recovery_id is not None and not TRANSACTION_ID_RE.fullmatch(recovery_id):
        return ["transaction_recovery_id_invalid"]

    staging = root / "staging"
    lock_path = staging / "promotion.lock"
    transactions = staging / "transactions"
    lock_id: str | None = None
    lock_present = lock_path.exists() or lock_path.is_symlink()
    if lock_present:
        if lock_path.is_symlink() or not lock_path.is_file():
            issues.append("transaction_lock_malformed")
        else:
            try:
                raw_lock = lock_path.read_bytes()
            except OSError:
                issues.append("transaction_lock_unreadable")
            else:
                try:
                    lock_text = raw_lock.decode("utf-8")
                except UnicodeDecodeError:
                    issues.append("transaction_lock_malformed")
                else:
                    if (
                        b"\r" in raw_lock
                        or not lock_text.endswith("\n")
                        or lock_text.count("\n") != 1
                        or not TRANSACTION_ID_RE.fullmatch(lock_text[:-1])
                    ):
                        issues.append("transaction_lock_malformed")
                    else:
                        lock_id = lock_text[:-1]

    active: list[str] = []
    terminal: list[str] = []
    if transactions.exists() or transactions.is_symlink():
        if transactions.is_symlink() or not transactions.is_dir():
            issues.append("transaction_journal_root_malformed")
        else:
            for entry in sorted(transactions.iterdir(), key=lambda item: item.name):
                if (
                    entry.is_symlink()
                    or not entry.is_dir()
                    or not TRANSACTION_ID_RE.fullmatch(entry.name)
                ):
                    issues.append(f"transaction_journal_entry_malformed:{entry.name}")
                    continue
                journal_path = entry / "journal.json"
                if journal_path.is_symlink() or not journal_path.is_file():
                    issues.append(f"transaction_journal_missing:{entry.name}")
                    continue

                def unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
                    result: dict[str, object] = {}
                    for key, value in pairs:
                        if key in result:
                            raise ValueError(f"duplicate JSON key: {key}")
                        result[key] = value
                    return result

                try:
                    journal_raw = journal_path.read_bytes()
                    journal_text = journal_raw.decode("utf-8")
                    journal = json.loads(
                        journal_text,
                        object_pairs_hook=unique_object,
                    )
                except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError):
                    issues.append(f"transaction_journal_malformed:{entry.name}")
                    continue
                if not isinstance(journal, dict):
                    issues.append(f"transaction_journal_malformed:{entry.name}")
                    continue
                transaction_id = journal.get("transaction_id")
                state = journal.get("state")
                if transaction_id != entry.name or not isinstance(state, str):
                    issues.append(f"transaction_journal_identity_mismatch:{entry.name}")
                    continue
                if state in TRANSACTION_ACTIVE_STATES:
                    active.append(entry.name)
                elif state in TRANSACTION_TERMINAL_STATES:
                    terminal.append(entry.name)
                else:
                    issues.append(f"transaction_journal_state_invalid:{entry.name}")

    if len(active) > 1:
        issues.append("multiple_active_transaction_journals")

    if lock_present:
        if lock_id is None:
            pass
        elif not active:
            issues.append(f"transaction_lock_without_active_journal:{lock_id}")
        elif len(active) == 1 and lock_id != active[0]:
            issues.append(
                f"transaction_lock_journal_id_mismatch:{lock_id}:{active[0]}"
            )
        elif len(active) == 1:
            active_id = active[0]
            if recovery_id is None:
                issues.append(f"transaction_active:{active_id}")
            elif recovery_id != active_id:
                issues.append(
                    f"transaction_recovery_id_mismatch:{recovery_id}:{active_id}"
                )
    elif active:
        issues.append("transaction_nonterminal_journal_without_lock:" + ",".join(active))

    if recovery_id is not None and not (
        lock_id == recovery_id and active == [recovery_id]
    ):
        if not any(issue.startswith("transaction_recovery_id_") for issue in issues):
            issues.append(f"transaction_recovery_has_no_matching_active_state:{recovery_id}")
    return issues


def candidate_local_staging_issues(root: Path) -> list[str]:
    """Keep operational promotion state out of a candidate's nested staging dir."""
    staging = root / "staging"
    if not staging.is_dir():
        return []
    return [
        f"candidate_local_staging_entry_forbidden:{entry.name}"
        for entry in sorted(staging.iterdir(), key=lambda item: item.name)
        if entry.name != "live-base-waterline.sha256"
    ]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def chapter_files(root: Path, directory_name: str = "chapters") -> list[tuple[int, Path]]:
    result: list[tuple[int, Path]] = []
    directory = root / directory_name
    if not directory.is_dir():
        return result
    for path in directory.iterdir():
        match = CHAPTER_RE.match(path.name)
        if path.is_file() and match:
            result.append((int(match.group("number")), path))
    return sorted(result)


def invalid_direct_markdown_filenames(
    root: Path, directory_name: str, allowed_nonchapters: set[str] | None = None
) -> list[str]:
    directory = root / directory_name
    if not directory.is_dir():
        return []
    allowed = allowed_nonchapters or set()
    return sorted(
        path.name
        for path in directory.iterdir()
        if path.is_file()
        and path.suffix.lower() == ".md"
        and path.name not in allowed
        and not CHAPTER_RE.fullmatch(path.name)
    )


def load_manifest(path: Path) -> tuple[dict[str, str], list[str]]:
    entries: dict[str, str] = {}
    invalid: list[str] = []
    if not path.is_file():
        return entries, invalid
    for number, raw in enumerate(read_utf8(path).splitlines(), start=1):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        match = HASH_RE.fullmatch(raw)
        if not match:
            invalid.append(f"line {number}: {raw}")
            continue
        exact_path = match.group("path")
        if "\\" in exact_path or exact_path.startswith("./"):
            invalid.append(f"line {number}: noncanonical path {exact_path}")
            continue
        if exact_path in entries:
            invalid.append(f"line {number}: duplicate path {exact_path}")
            continue
        entries[exact_path] = match.group("hash")
    return entries, invalid


def manifest_hash_for(entries: dict[str, str], relative: str) -> str | None:
    return entries.get(relative)


def ledger_sections(path: Path) -> dict[int, str]:
    if not path.is_file():
        return {}
    text = read_utf8(path)
    matches = list(LEDGER_HEADING_RE.finditer(text))
    sections: dict[int, str] = {}
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        sections[int(match.group("number"))] = text[match.start():end]
    return sections


def arc_sections(path: Path) -> dict[int, str]:
    if not path.is_file():
        return {}
    text = read_utf8(path)
    matches = list(ARC_HEADING_RE.finditer(text))
    sections: dict[int, str] = {}
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        sections[int(match.group("number"))] = text[match.start():end]
    return sections


def duplicate_heading_numbers(path: Path, pattern: re.Pattern[str]) -> list[int]:
    if not path.is_file():
        return []
    counts: dict[int, int] = defaultdict(int)
    for match in pattern.finditer(read_utf8(path)):
        counts[int(match.group("number"))] += 1
    return sorted(number for number, count in counts.items() if count > 1)


def inline_values(text: str, aliases: tuple[str, ...]) -> list[str | None]:
    """Read every matching single-line Markdown field value."""
    values: list[str | None] = []
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith(("- ", "* ")):
            line = line[2:].strip()
        for alias in aliases:
            if line.lower().startswith(alias.lower()):
                values.append(line[len(alias):].strip().strip("`") or None)
                break
    return values


def inline_value(text: str, aliases: tuple[str, ...]) -> str | None:
    """Read the first matching single-line Markdown field value."""
    values = inline_values(text, aliases)
    return values[0] if values else None


def named_value(text: str, name: str) -> str | None:
    return inline_value(text, (f"{name}:",))


def named_values(text: str, name: str) -> list[str | None]:
    return inline_values(text, (f"{name}:",))


def is_placeholder(value: str | None) -> bool:
    if value is None:
        return True
    normalized = value.strip().strip("`").strip()
    if not normalized:
        return True
    upper = normalized.upper()
    if upper in {"TBD", "TODO", "UNKNOWN", "PROPOSED", "...", "NONE", "N/A"}:
        return True
    if upper.startswith(("TBD ", "TBD—", "TBD-", "TODO ", "UNKNOWN ", "PROPOSED ")):
        return True
    if re.search(
        r"\[(?:TBD|TODO|FILL\b[^\]]*|INSERT\b[^\]]*|PLACEHOLDER)\]",
        upper,
    ):
        return True
    if re.search(r"<[^>]+>|C#{3}|A#{3}|YYYY-MM-DD|\[PATHS?\]|\bV#\b", upper):
        return True
    return upper.startswith(("NONE OR ", "NONE / "))


def viable_story_engine_verdict(value: str | None) -> bool:
    if value is None:
        return False
    normalized = value.strip().strip("`").strip()
    return normalized.upper() == "VIABLE"


def substantive_story_engine_support(value: str | None) -> bool:
    if not substantive_required(value):
        return False
    normalized = re.sub(r"\s+", " ", value.strip().strip("`").strip())
    if len(normalized) < 6:
        return False
    return not re.match(
        r"(?is)^(?:"
        r"evidence\s+pending\b|pending\b|no\s+evidence\b|awaiting\s+evidence\b|"
        r"unsupported\b|unverified\b|not\s+(?:yet\s+)?supported\b|"
        r"to\s+be\s+(?:verified|supported)\b|"
        r"证据待补|暂无证据|尚无证据|无证据|等待证据|待验证|未验证|缺乏证据|未获支持"
        r")",
        normalized,
    )


def valid_iso_date(value: str | None) -> bool:
    if is_placeholder(value):
        return False
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value.strip()):
        return False
    try:
        date.fromisoformat(value.strip())
    except (TypeError, ValueError):
        return False
    return True


def parse_chapter_range(value: str | None) -> tuple[int, int] | None:
    if value is None:
        return None
    match = CHAPTER_RANGE_RE.fullmatch(value.strip())
    if not match:
        return None
    start, end = int(match.group("start")), int(match.group("end"))
    return (start, end) if start <= end else None


def parse_chapter_id(value: str | None) -> int | None:
    if value is None:
        return None
    match = CHAPTER_ID_RE.fullmatch(value.strip().upper())
    return int(match.group("number")) if match else None


def justified_inactive(value: str | None) -> bool:
    if value is None:
        return False
    return bool(
        re.fullmatch(
            r"(?is)None\s*(?:—|–|-)\s*not active under the approved constitution"
            r"\s*(?:—|–|-)\s*\S.{2,}",
            value.strip().strip("`").strip(),
        )
    )


def substantive_or_inactive(value: str | None) -> bool:
    if is_placeholder(value):
        return False
    normalized = value.strip().strip("`").strip() if value else ""
    if re.match(r"(?i)^None\b", normalized):
        return justified_inactive(normalized) or bool(
            re.fullmatch(
                r"(?is)None\s*(?:—|–|-)\s*approved complete cadence\s*(?:—|–|-)\s*\S.{2,}",
                normalized,
            )
        )
    return len(normalized) >= 3


def substantive_required(value: str | None) -> bool:
    if is_placeholder(value) or justified_inactive(value):
        return False
    normalized = value.strip().strip("`").strip() if value else ""
    if re.match(r"(?i)^None\b", normalized):
        return False
    return len(normalized) >= 3


def valid_pipe_signature(
    value: str | None,
    expected_parts: tuple[str, ...],
    *,
    allow_inactive: bool = False,
) -> bool:
    if allow_inactive and justified_inactive(value):
        return True
    if is_placeholder(value):
        return False
    parts = [part.strip().strip("`") for part in (value or "").split("|")]
    if len(parts) != len(expected_parts):
        return False
    for part, label in zip(parts, expected_parts):
        normalized = re.sub(r"\s+", " ", part).strip().casefold()
        if not normalized or is_placeholder(part):
            return False
        if normalized.startswith("none") and not (
            justified_inactive(part)
            or re.fullmatch(
                r"(?is)None\s*(?:—|–|-)\s*approved complete cadence"
                r"\s*(?:—|–|-)\s*\S.{2,}",
                part.strip(),
            )
        ):
            return False
        if normalized in {label.casefold(), f"<{label}>".casefold()}:
            return False
    return True


def route_sections(text: str) -> tuple[dict[int, tuple[str, str]], list[int]]:
    heading_re = re.compile(
        r"(?im)^##\s+Route\s+(?P<number>[1-3])\s*(?:—|–|-)\s*(?P<name>[^\r\n]+)\s*$"
    )
    matches = list(heading_re.finditer(text))
    sections: dict[int, tuple[str, str]] = {}
    duplicates: list[int] = []
    for index, match in enumerate(matches):
        number = int(match.group("number"))
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        if number in sections:
            duplicates.append(number)
        sections[number] = (match.group("name").strip(), text[match.start():end])
    return sections, duplicates


def navigation_registry_rows(text: str) -> tuple[dict[str, list[str]], list[str]]:
    rows: dict[str, list[str]] = {}
    duplicates: list[str] = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line.startswith("|") or not line.endswith("|"):
            continue
        cells = [cell.strip().strip("`") for cell in line.strip("|").split("|")]
        if len(cells) < 5 or not cells[0] or set(cells[0]) <= {"-", ":"}:
            continue
        first = cells[0]
        if first in {"路径或受清单管理的文件组", "Path or manifest-governed file group"}:
            continue
        if first.startswith("chapters/"):
            key = "chapters/"
        elif first.startswith("reviews/"):
            key = "reviews/"
        elif first.startswith("briefs/") and ("（" in first or "(" in first):
            key = "briefs/"
        elif first.startswith("drafts/") and ("（" in first or "(" in first):
            key = "drafts/"
        elif first.startswith("source/") and ("（" in first or "(" in first):
            key = "source/"
        elif first.startswith("data/modules/") and ("（" in first or "(" in first):
            key = "data/modules/"
        else:
            key = first
        if key in rows:
            duplicates.append(key)
        rows[key] = cells
    return rows, duplicates


def navigation_issues(
    root: Path,
    *,
    source_mode: str | None,
    composition_mode: str | None,
    active_module_artifacts: set[str],
) -> list[str]:
    issues: list[str] = []
    navigation_path = root / NAVIGATION_FILENAME
    lookalikes: list[str] = []
    if root.is_dir():
        for path in root.iterdir():
            if (
                not path.is_file()
                or path.suffix.lower() != ".md"
                or path.name == NAVIGATION_FILENAME
            ):
                continue
            name_signal = "项目导航" in path.stem or bool(
                re.search(r"(?i)project[-_ ]?(?:navigation|nav)", path.stem)
            )
            content_signal = False
            try:
                candidate_text = read_utf8(path)
            except UnicodeDecodeError:
                candidate_text = ""
            if candidate_text:
                navigation_labels = (
                    "项目目标：",
                    "当前阶段：",
                    "当前正式版本：",
                    "当前主入口：",
                    "下一步任务：",
                )
                content_signal = sum(
                    1 for label in navigation_labels if label in candidate_text
                ) >= 4
            if name_signal or content_signal:
                lookalikes.append(path.name)
    lookalikes.sort()
    issues.extend(f"duplicate_or_parallel_project_navigation:{name}" for name in lookalikes)
    if not navigation_path.is_file():
        return issues + [f"missing_project_navigation:{NAVIGATION_FILENAME}"]

    text = read_utf8(navigation_path)
    navigation_fields = {
        "project_goal": ("项目目标：", "项目目标:", "Project goal:"),
        "current_stage": ("当前阶段：", "当前阶段:", "Current stage:"),
        "current_official_version": (
            "当前正式版本：",
            "当前正式版本:",
            "Current official version:",
        ),
        "last_updated": ("最近更新时间：", "最近更新时间:", "Last updated:"),
        "current_main_entry": (
            "当前主入口：",
            "当前主入口:",
            "Current main entry:",
        ),
        "next_task": ("下一步任务：", "下一步任务:", "Next task:"),
    }
    field_values: dict[str, str | None] = {}
    for key, aliases in navigation_fields.items():
        values = inline_values(text, aliases)
        if len(values) != 1:
            issues.append(f"project_navigation_field_count_invalid:{key}")
            continue
        field_values[key] = values[0]
        if is_placeholder(values[0]):
            issues.append(f"project_navigation_field_empty:{key}")
    if "last_updated" in field_values and not valid_iso_date(field_values["last_updated"]):
        issues.append("project_navigation_last_updated_invalid")

    main_entry = field_values.get("current_main_entry")
    if main_entry and not is_placeholder(main_entry):
        normalized_entry = main_entry.strip().strip("`").replace("\\", "/").removeprefix("./")
        entry_path = (root / normalized_entry).resolve()
        try:
            entry_path.relative_to(root)
        except ValueError:
            issues.append("project_navigation_main_entry_outside_project")
        else:
            if not entry_path.exists():
                issues.append("project_navigation_main_entry_not_found")

    rows, duplicates = navigation_registry_rows(text)
    issues.extend(f"duplicate_project_navigation_registry_row:{key}" for key in duplicates)
    required_paths = {f"data/{name}" for name in REQUIRED_DATA_FILES}
    required_paths.update({"chapters/", "manifest/chapter-hashes.sha256", "reviews/"})
    if source_mode == "born-digital":
        required_paths.add("source/provenance.md")
    elif source_mode == "imported-manuscript":
        required_paths.update(
            {
                "source/original-manuscript.*",
                "source/normalized-manuscript.md",
                "source/source-audit.json",
            }
        )
    if composition_mode == "provisional-manuscript":
        required_paths.update(
            {
                "drafts/00-draft-state.md",
                "manifest/draft-hashes.sha256",
            }
        )
    if (root / "data" / "12-platform-profile.md").is_file():
        required_paths.add("data/12-platform-profile.md")
    if any((root / "briefs").glob("*.md")):
        required_paths.add("briefs/")
    required_paths.update(active_module_artifacts)

    def registry_covers(required: str) -> bool:
        if required in rows:
            return True
        if required == "source/original-manuscript.*":
            if "source/" in rows:
                return True
            return any(
                key.startswith("source/original-manuscript.") for key in rows
            )
        prefixes = ("source/", "drafts/", "briefs/", "data/modules/")
        return any(
            group in rows and required.startswith(group)
            for group in prefixes
        )

    for required in sorted(required_paths):
        if not registry_covers(required):
            issues.append(f"project_navigation_registry_missing:{required}")

    for key, cells in rows.items():
        if len(cells) < 5:
            issues.append(f"project_navigation_registry_row_invalid:{key}")
            continue
        if is_placeholder(cells[1]):
            issues.append(f"project_navigation_registry_purpose_empty:{key}")
        if cells[2].strip().upper() != "CURRENT":
            issues.append(f"project_navigation_registry_status_not_current:{key}")
        if is_placeholder(cells[3]):
            issues.append(f"project_navigation_registry_version_empty:{key}")
        if not valid_iso_date(cells[4]):
            issues.append(f"project_navigation_registry_date_invalid:{key}")
        if key.endswith("/"):
            allowed_groups = {
                "source/",
                "chapters/",
                "drafts/",
                "briefs/",
                "reviews/",
                "data/modules/",
            }
            if key not in allowed_groups:
                issues.append(f"project_navigation_registry_group_invalid:{key}")
                continue
            group_path = (root / key).resolve()
            try:
                group_path.relative_to(root)
            except ValueError:
                issues.append(f"project_navigation_registry_path_outside_project:{key}")
            else:
                if not group_path.is_dir():
                    issues.append(f"project_navigation_registry_group_not_found:{key}")
        else:
            if "*" in key:
                issues.append(f"project_navigation_registry_wildcard_forbidden:{key}")
                continue
            registered_path = (root / key).resolve()
            try:
                registered_path.relative_to(root)
            except ValueError:
                issues.append(f"project_navigation_registry_path_outside_project:{key}")
            else:
                if not registered_path.is_file():
                    issues.append(f"project_navigation_registry_file_not_found:{key}")
    return issues


def strict_route_candidate_issues(
    root: Path,
    route_text: str,
    arc_id: str,
    planned_range: tuple[int, int],
    *,
    evidence_root: Path | None = None,
) -> list[str]:
    issues: list[str] = []
    expected_title = f"# {arc_id} route comparison"
    if route_text.splitlines()[:1] != [expected_title]:
        issues.append(f"arc_route_artifact_title_invalid:{arc_id}")
    briefs_dir = root / "briefs"
    if briefs_dir.is_dir():
        expected_name = f"{arc_id}-route-comparison.md"
        for path in briefs_dir.iterdir():
            lowered = path.name.casefold()
            if (
                path.name != expected_name
                and path.name.startswith(arc_id)
                and "route" in lowered
                and "comparison" in lowered
            ):
                issues.append(
                    f"parallel_current_route_artifact:{arc_id}:{path.name}"
                )
    artifact_fields = {
        "structural_scope": ("Structural unit and approved scope:",),
        "sources_hashes": ("Sources and hashes:",),
        "attraction_route": ("Attraction contract route:",),
        "fixed_flexible": ("Fixed outcomes and flexible decisions:",),
        "why_strongest": (
            "Why this route is strongest under the approved attraction contract:",
        ),
        "why_rejected": (
            "Why rejected routes remain weaker or protect a different author-owned value:",
        ),
        "story_engine_verdict": ("Story-engine verdict:",),
    }
    artifact_values: dict[str, str | None] = {}
    for key, aliases in artifact_fields.items():
        values = inline_values(route_text, aliases)
        if len(values) != 1:
            issues.append(f"arc_route_artifact_field_count_invalid:{arc_id}:{key}")
        elif not substantive_required(values[0]):
            issues.append(f"arc_route_artifact_field_empty:{arc_id}:{key}")
        else:
            artifact_values[key] = values[0]
    expected_scope = (
        f"{arc_id} | C{planned_range[0]:03d}-C{planned_range[1]:03d}"
    )
    if (artifact_values.get("structural_scope") or "").strip() != expected_scope:
        issues.append(f"arc_route_artifact_scope_mismatch:{arc_id}")
    if "sources_hashes" in artifact_values:
        issues.extend(
            evidence_binding_issues(
                evidence_root or root,
                artifact_values["sources_hashes"],
                issue_prefix=f"arc_route_artifact_sources:{arc_id}",
            )
        )
    if (artifact_values.get("story_engine_verdict") or "").strip().upper() != "VIABLE":
        issues.append(f"arc_route_artifact_story_engine_not_viable:{arc_id}")

    candidates, duplicates = route_sections(route_text)
    issues.extend(f"arc_route_candidate_duplicate:{arc_id}:Route{number}" for number in duplicates)
    for number in (1, 2):
        if number not in candidates:
            issues.append(f"arc_route_candidate_missing:{arc_id}:Route{number}")
    if 3 not in candidates:
        issues.append(f"arc_route_third_candidate_state_missing:{arc_id}")
    h2_headings = re.findall(r"(?m)^##\s+[^\r\n]+[ \t]*$", route_text)
    expected_h2: list[str] = ["## Route candidates"]
    for number in (1, 2, 3):
        candidate = candidates.get(number)
        if candidate is not None:
            expected_h2.append(f"## Route {number} — {candidate[0]}")
    expected_h2.append("## Decision")
    if h2_headings != expected_h2:
        issues.append(f"arc_route_artifact_heading_schema_invalid:{arc_id}")

    candidate_fields: tuple[tuple[str, tuple[str, ...], bool], ...] = (
        ("movement_exit", ("Governing movement and exit state:",), False),
        (
            "care_expectation",
            ("Object of care and specific forward expectation:",),
            False,
        ),
        ("desire_pressure", ("Character desire and active pressure:",), False),
        (
            "self_explanation",
            (
                "Present self-explanation, protected self-image or relationship mask, when active; otherwise `None—not active under the approved constitution — <evidence-based reason>`:",
            ),
            True,
        ),
        ("uncertainty", ("Credible uncertainty or openness:",), False),
        (
            "cost_persistence",
            (
                "Incompatible desire or value; who gains, who bears the cost, and how long it persists, when active; otherwise `None—not active under the approved constitution — <evidence-based reason>`:",
            ),
            True,
        ),
        (
            "promise_relation",
            (
                "Promise-line causal transmission under a braided topology, or the approved contrast, convergence, relay, parallel, or other relation:",
            ),
            False,
        ),
        ("payoff_residue", ("Payoff, residue, and next-unit capacity:",), False),
        ("surface_difference", ("Difference from recent surface signature:",), False),
        (
            "protected_value",
            (
                "Protected value and value sacrificed, when active; otherwise `None—not active under the approved constitution — <evidence-based reason>`:",
            ),
            True,
        ),
    )
    fingerprints: dict[int, tuple[str, ...]] = {}
    deep_signatures: dict[int, str] = {}
    selectable_names: dict[int, str] = {}
    for number, (name, section) in sorted(candidates.items()):
        if number == 3 and re.fullmatch(
            r"(?is)None\s*(?:—|–|-)\s*no third materially distinct route",
            name,
        ):
            continue
        selectable_names[number] = name
        if re.match(r"(?i)^None\b", name):
            issues.append(f"arc_route_candidate_name_invalid:{arc_id}:Route{number}")
        fingerprint: list[str] = []
        for key, aliases, allow_inactive in candidate_fields:
            values = inline_values(section, aliases)
            if len(values) != 1:
                issues.append(
                    f"arc_route_candidate_field_count_invalid:{arc_id}:Route{number}:{key}"
                )
            elif not (
                substantive_or_inactive(values[0])
                if allow_inactive
                else substantive_required(values[0])
            ):
                issues.append(
                    f"arc_route_candidate_field_empty:{arc_id}:Route{number}:{key}"
                )
            else:
                fingerprint.append(re.sub(r"\s+", " ", values[0] or "").strip().casefold())
        deep_values = inline_values(section, ("Deep-solution signature:",))
        if len(deep_values) != 1:
            issues.append(
                f"arc_route_candidate_field_count_invalid:{arc_id}:Route{number}:deep_solution_signature"
            )
        elif not valid_pipe_signature(deep_values[0], DEEP_SOLUTION_PARTS):
            issues.append(
                f"arc_route_candidate_deep_signature_invalid:{arc_id}:Route{number}"
            )
        else:
            deep_signature = re.sub(
                r"\s+", " ", deep_values[0] or ""
            ).strip().casefold()
            fingerprint.append(deep_signature)
            deep_signatures[number] = deep_signature
        fingerprints[number] = tuple(fingerprint)
    for left_index, left in enumerate(sorted(fingerprints)):
        for right in sorted(fingerprints)[left_index + 1:]:
            if fingerprints[left] and fingerprints[left] == fingerprints[right]:
                issues.append(
                    f"arc_route_candidates_not_distinct:{arc_id}:"
                    f"Route{left},Route{right}"
                )
            if (
                left in deep_signatures
                and right in deep_signatures
                and deep_signatures[left] == deep_signatures[right]
            ):
                issues.append(
                    f"arc_route_deep_solutions_not_distinct:{arc_id}:"
                    f"Route{left},Route{right}"
                )
    selected_values = inline_values(
        route_text, ("Selected route or author decision required:",)
    )
    if len(selected_values) != 1:
        issues.append(f"arc_route_artifact_selection_count_invalid:{arc_id}")
    else:
        selected = (selected_values[0] or "").strip().strip("`")
        selected_match = re.fullmatch(
            r"Route (?P<number>[1-3]) — (?P<name>[^\r\n]+)", selected
        )
        if selected_match is None:
            issues.append(f"arc_route_artifact_selection_invalid:{arc_id}")
        else:
            selected_number = int(selected_match.group("number"))
            if (
                selected_number not in selectable_names
                or selected_match.group("name") != selectable_names[selected_number]
            ):
                issues.append(
                    f"arc_route_artifact_selection_not_candidate:{arc_id}"
                )
    return issues


def parse_evidence_bindings(value: str | None) -> list[tuple[str, str]] | None:
    if value is None:
        return None
    normalized = value.strip().strip("`")
    tokens = normalized.split("; ")
    if not tokens or ";".join(tokens) != normalized.replace("; ", ";"):
        return None
    bindings: list[tuple[str, str]] = []
    for token in tokens:
        match = EVIDENCE_BINDING_RE.fullmatch(token)
        if not match:
            return None
        bindings.append((match.group("path"), match.group("hash")))
    return bindings


def historical_promoted_draft_surrogate(
    root: Path,
    relative: str,
    expected_hash: str,
) -> Path | None:
    """Resolve a retired direct draft to its byte-identical promoted canon file."""
    match = re.fullmatch(r"drafts/C(?P<number>\d{3,})\.md", relative)
    if match is None:
        return None
    chapter_id = f"C{int(match.group('number')):03d}"
    retired_draft = root / relative
    canonical = root / "chapters" / f"{chapter_id}.md"
    brief = root / "briefs" / f"{chapter_id}-execution-brief.md"
    if (
        retired_draft.exists()
        or retired_draft.is_symlink()
        or not canonical.is_file()
        or canonical.is_symlink()
        or not brief.is_file()
        or brief.is_symlink()
        or sha256(canonical) != expected_hash
    ):
        return None
    try:
        brief_text = read_utf8(brief)
    except UnicodeDecodeError:
        return None
    targets = inline_values(brief_text, ("Chapter text target:",))
    if len(targets) != 1 or (targets[0] or "").strip().strip("`") != relative:
        return None
    return canonical


def evidence_binding_issues(
    root: Path,
    value: str | None,
    *,
    issue_prefix: str,
) -> list[str]:
    """Validate `relative/path@sha256; ...` evidence against real project bytes."""
    bindings = parse_evidence_bindings(value)
    if bindings is None:
        return [f"{issue_prefix}_evidence_binding_invalid"]
    issues: list[str] = []
    seen_paths: set[str] = set()
    for relative, expected_hash in bindings:
        if (
            relative.startswith(("/", "./"))
            or "\\" in relative
            or any(part in {".", ".."} for part in relative.split("/"))
            or relative in seen_paths
        ):
            issues.append(f"{issue_prefix}_evidence_path_invalid:{relative}")
            continue
        seen_paths.add(relative)
        named_evidence_path = root / relative
        if named_evidence_path.is_symlink():
            issues.append(f"{issue_prefix}_evidence_symlink_forbidden:{relative}")
            continue
        evidence_path = named_evidence_path.resolve()
        try:
            evidence_path.relative_to(root)
        except ValueError:
            issues.append(f"{issue_prefix}_evidence_outside_project:{relative}")
            continue
        if not evidence_path.is_file():
            if historical_promoted_draft_surrogate(
                root, relative, expected_hash
            ) is None:
                issues.append(f"{issue_prefix}_evidence_not_found:{relative}")
        elif sha256(evidence_path) != expected_hash:
            issues.append(f"{issue_prefix}_evidence_hash_mismatch:{relative}")
    return issues


def candidate_history_source_issues(
    root: Path,
    bindings: list[tuple[str, str]] | None,
    *,
    candidate_scope: tuple[int, int] | None,
    candidate_replacement_numbers: set[int] | None,
    issue_prefix: str,
) -> list[str]:
    """Reject history that exists only because an unapproved candidate minted it.

    A candidate may reuse an exact history object already present in the live
    project.  Its sole candidate-local exception is the old live chapter copied
    for a locked replacement in the current approved candidate scope.
    """
    if (
        bindings is None
        or root.name != "current-candidate"
        or root.parent.name != "staging"
    ):
        return []
    live_root = root.parent.parent
    replacement_numbers = candidate_replacement_numbers or set()
    history_pattern = re.compile(
        r"(?P<namespace>chapters|drafts)/history/"
        r"[A-Za-z0-9][A-Za-z0-9._-]*/C(?P<number>\d{3,})\.md"
    )
    issues: list[str] = []
    for relative, expected_hash in bindings:
        match = history_pattern.fullmatch(relative)
        if match is None:
            continue
        candidate_path = root / relative
        live_history_path = live_root / relative
        if live_history_path.is_file() and not live_history_path.is_symlink():
            if (
                not candidate_path.is_file()
                or candidate_path.is_symlink()
                or candidate_path.read_bytes() != live_history_path.read_bytes()
                or sha256(live_history_path) != expected_hash
            ):
                issues.append(f"{issue_prefix}_history_mismatch_live:{relative}")
            continue

        number = int(match.group("number"))
        live_old = live_root / "chapters" / f"C{number:03d}.md"
        candidate_local_replacement = (
            match.group("namespace") == "chapters"
            and candidate_scope is not None
            and candidate_scope[0] <= number <= candidate_scope[1]
            and number in replacement_numbers
            and live_old.is_file()
            and not live_old.is_symlink()
            and candidate_path.is_file()
            and not candidate_path.is_symlink()
            and candidate_path.read_bytes() == live_old.read_bytes()
            and sha256(live_old) == expected_hash
        )
        if not candidate_local_replacement:
            issues.append(f"{issue_prefix}_history_not_qualified:{relative}")
    return issues


def approval_authority_issues(value: str | None, *, issue_prefix: str) -> list[str]:
    """Accept only the two explicit, dated approval-authority forms."""
    normalized = (value or "").strip().strip("`")
    approval = re.fullmatch(
        r"APPROVED — authority=(?P<authority>USER|DELEGATED-WITHIN-OUTLINE) "
        r"— approved-on=(?P<approved_on>\d{4}-\d{2}-\d{2})",
        normalized,
    )
    if approval and valid_iso_date(approval.group("approved_on")):
        return []
    issues: list[str] = []
    if not normalized.startswith("APPROVED"):
        issues.append(f"{issue_prefix}_not_approved")
    authority = re.search(r"(?:^| — )authority=([^\s—]+)", normalized)
    if authority is None or authority.group(1) not in {
        "USER",
        "DELEGATED-WITHIN-OUTLINE",
    }:
        issues.append(f"{issue_prefix}_approval_authority_invalid")
    dates = re.findall(r"(?:^| — )approved-on=(\d{4}-\d{2}-\d{2})(?:$| — )", normalized)
    if len(dates) != 1 or not valid_iso_date(dates[0]):
        issues.append(f"{issue_prefix}_approval_date_invalid")
    issues.append(f"{issue_prefix}_approval_syntax_invalid")
    return issues


def delegated_arc_authority_issues(
    rules_text: str,
    *,
    planned_range: tuple[int, int],
    approval_value: str | None,
    arc_id: str,
) -> list[str]:
    """Ensure a delegated arc approval stays inside both dated authority ranges."""
    normalized = (approval_value or "").strip().strip("`")
    approval = re.fullmatch(
        r"APPROVED — authority=(?P<authority>USER|DELEGATED-WITHIN-OUTLINE) "
        r"— approved-on=(?P<approved_on>\d{4}-\d{2}-\d{2})",
        normalized,
    )
    if approval is None or approval.group("authority") != "DELEGATED-WITHIN-OUTLINE":
        return []

    issues: list[str] = []
    direction_match = DIRECTION_MODE_RE.search(rules_text)
    direction_mode = direction_match.group("mode").lower() if direction_match else None
    if direction_mode != "delegated-within-outline":
        issues.append(f"delegated_arc_requires_delegated_direction_mode:{arc_id}")

    scopes = (
        ("delegation", parse_chapter_range(named_value(rules_text, "direction_delegation_scope"))),
        ("current_direction", parse_chapter_range(named_value(rules_text, "current_direction_scope"))),
    )
    for label, scope in scopes:
        if scope is None or not (
            scope[0] <= planned_range[0] and scope[1] >= planned_range[1]
        ):
            issues.append(f"delegated_arc_{label}_scope_does_not_cover_plan:{arc_id}")

    approval_date = approval.group("approved_on")
    for label, field in (
        ("delegation", "direction_delegation_date"),
        ("current_direction", "current_direction_approved_on"),
    ):
        authority_date = named_value(rules_text, field)
        if not valid_iso_date(authority_date) or not valid_iso_date(approval_date):
            issues.append(f"delegated_arc_{label}_date_invalid:{arc_id}")
        elif approval_date < (authority_date or ""):
            issues.append(f"delegated_arc_approval_predates_{label}:{arc_id}")
    return issues


def execution_brief_issues(
    root: Path,
    *,
    chapter_number: int,
    candidate_writer_numbers: set[int] | None = None,
    candidate_scope: tuple[int, int] | None = None,
    candidate_replacement_numbers: set[int] | None = None,
    allow_legacy_v1: bool = False,
) -> tuple[list[str], str | None]:
    """Bind the Writer-visible A+C snapshot and every A-authorized source hash."""
    chapter_id = f"C{chapter_number:03d}"
    relative = f"briefs/{chapter_id}-execution-brief.md"
    path = root / relative
    if not path.is_file():
        return [f"missing_execution_brief:{chapter_id}"], None
    raw = path.read_bytes()
    issues: list[str] = []
    if b"\r" in raw:
        issues.append(f"execution_brief_non_lf_endings:{chapter_id}")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return issues + [f"execution_brief_not_utf8:{chapter_id}"], None

    expected_heading = f"# {chapter_id} execution brief"
    if text.splitlines()[:1] != [expected_heading]:
        issues.append(f"execution_brief_chapter_heading_invalid:{chapter_id}")
    heading_patterns = {
        "a": re.compile(
            re.escape("## A. Fact guardrail — writer-visible\n".encode("utf-8")),
            re.MULTILINE,
        ),
        "b": re.compile(
            re.escape(
                "## B. Editor-only narrative design record — do not pass wholesale to Writer\n".encode(
                    "utf-8"
                )
            ),
            re.MULTILINE,
        ),
        "c": re.compile(
            re.escape(
                "## C. Writer-facing execution subset — pass only this section with section A and A-listed prose\n".encode(
                    "utf-8"
                )
            ),
            re.MULTILINE,
        ),
    }
    matches = {key: list(pattern.finditer(raw)) for key, pattern in heading_patterns.items()}
    if any(len(found) != 1 for found in matches.values()):
        return issues + [f"execution_brief_section_count_invalid:{chapter_id}"], None
    a_match, b_match, c_match = matches["a"][0], matches["b"][0], matches["c"][0]
    if not (a_match.start() < b_match.start() < c_match.start()):
        return issues + [f"execution_brief_section_order_invalid:{chapter_id}"], None

    next_h2 = re.search(br"(?m)^##\s+", raw[c_match.end():])
    c_end = c_match.end() + next_h2.start() if next_h2 else len(raw)
    if next_h2:
        next_heading_line = raw[c_end:].split(b"\n", 1)[0].decode("utf-8")
        if next_heading_line != "## Persistence and handoff rule":
            issues.append(f"execution_brief_unexpected_h2_after_c:{chapter_id}")
    a_bytes = raw[a_match.start():b_match.start()]
    c_bytes = raw[c_match.start():c_end]

    status_values = inline_values(text[:a_match.start()], ("Status and approval scope:",))
    status_value = status_values[0] if len(status_values) == 1 else None
    status_match = re.fullmatch(
        r"APPROVED for (?P<chapter>C\d{3,}) within "
        r"(?P<arc>A\d{3,}) \| (?P<range>C\d{3,}-C\d{3,})",
        (status_value or "").strip().strip("`"),
    )
    approval_surface_values = inline_values(
        text[:a_match.start()], ("Approval-surface snapshot SHA-256:",)
    )
    approval_surface_value = (
        approval_surface_values[0] if len(approval_surface_values) == 1 else None
    )
    if len(approval_surface_values) > 1:
        issues.append(
            f"execution_brief_approval_surface_snapshot_count_invalid:{chapter_id}"
        )
    candidate_location = root.name == "current-candidate" and root.parent.name == "staging"
    current_candidate_chapter = bool(
        candidate_location
        and candidate_writer_numbers is not None
        and chapter_number in candidate_writer_numbers
    )
    if current_candidate_chapter:
        anchor_path = root / "staging" / "live-base-waterline.sha256"
        anchor_match = (
            re.fullmatch(
                br"[0-9a-f]{64}  data/08-archive-waterline\.md\n"
                br"(?P<approval>[0-9a-f]{64})  approval-surface\n",
                anchor_path.read_bytes(),
            )
            if anchor_path.is_file() and not anchor_path.is_symlink()
            else None
        )
        expected_approval_surface = (
            anchor_match.group("approval").decode("ascii")
            if anchor_match is not None
            else None
        )
        if approval_surface_value != expected_approval_surface:
            issues.append(
                f"execution_brief_candidate_approval_surface_mismatch:{chapter_id}"
            )
    else:
        expected_approval_surface = None
    target_values = inline_values(text[:a_match.start()], ("Chapter text target:",))
    target = (
        (target_values[0] or "").strip().strip("`")
        if len(target_values) == 1
        else None
    )
    expected_targets = {
        f"chapters/{chapter_id}.md",
        f"drafts/{chapter_id}.md",
    }
    historical_promoted_draft_target = bool(
        target == f"drafts/{chapter_id}.md"
        and (root / f"chapters/{chapter_id}.md").is_file()
        and not (root / target).exists()
        and not (root / target).is_symlink()
        and not current_candidate_chapter
    )
    if target not in expected_targets or not (
        (root / (target or "")).is_file() or historical_promoted_draft_target
    ):
        issues.append(f"execution_brief_target_invalid:{chapter_id}")
        target = None

    v2_required = (
        current_candidate_chapter
        or bool(target and target.startswith("drafts/"))
        or not allow_legacy_v1
    )
    v2_present = len(approval_surface_values) >= 1
    use_v2 = v2_required or v2_present
    if use_v2:
        if len(approval_surface_values) != 1:
            issues.append(f"execution_brief_v2_approval_surface_required:{chapter_id}")
        if status_match is None or status_match.group("chapter") != chapter_id:
            issues.append(f"execution_brief_status_invalid:{chapter_id}")
        if not current_candidate_chapter and not (
            approval_surface_value == "NONE—no serial candidate approval snapshot"
            or re.fullmatch(r"[0-9a-f]{64}", approval_surface_value or "")
        ):
            issues.append(
                f"execution_brief_approval_surface_snapshot_invalid:{chapter_id}"
            )
    elif len(status_values) != 1 or not substantive_required(status_value):
        issues.append(f"execution_brief_legacy_status_invalid:{chapter_id}")

    digest: str | None = None
    if target is not None:
        if use_v2:
            domain = (
                "WRITE-LONG-NOVEL-WRITER-INPUT-V2\n"
                f"{chapter_id}\nTARGET {target}\n"
                f"STATUS {(status_value or '').strip().strip('`')}\n"
                "APPROVAL-SURFACE "
                f"{(approval_surface_value or '').strip().strip('`')}\n"
            ).encode("utf-8")
        else:
            domain = (
                "WRITE-LONG-NOVEL-WRITER-INPUT-V1\n"
                f"{chapter_id}\nTARGET {target}\n"
            ).encode("ascii")
        digest = hashlib.sha256(
            domain + a_bytes + WRITER_INPUT_SEPARATOR + c_bytes
        ).hexdigest()
    digest_matches = list(WRITER_INPUT_HASH_RE.finditer(text))
    if len(digest_matches) != 1:
        issues.append(f"execution_brief_writer_input_hash_count_invalid:{chapter_id}")
    elif digest is None or digest_matches[0].group("hash").lower() != digest:
        issues.append(f"execution_brief_writer_input_hash_mismatch:{chapter_id}")

    a_text = a_bytes.decode("utf-8")
    c_text = c_bytes.decode("utf-8")
    a_fields = (
        "Writer-authorized prose paths with exact hashes:",
        "Structural unit and approved range:",
        "Opening state and relevant carryover:",
        "Controlling time facts and any comprehension need:",
        "Knowledge boundaries:",
        "Approved outcome, entry, and exit constraints:",
        "Fixed scene-order constraints, or `None—scene order remains flexible`:",
        "Relevant foreshadowing and persistent consequences:",
        "Inactive threads safe to defer, with factual reason:",
        "Forbidden contradictions and lock state:",
    )
    c_fields = (
        "Presently acknowledged aims, masks, means, and immediate pressure:",
        "Dominant chapter function:",
        "Scene-value priorities:",
        "Dominant reader-return contribution without design rationale:",
        "Authorized optional scene possibilities:",
        "Active narrator, time-display, tone, form, genre, platform, and aesthetic permissions:",
        "Locally inferable surface questions, with no final thematic answer or complete character diagnosis:",
        "Selected compact technique cards:",
    )

    def canonical_visible_section_issues(
        section_text: str,
        fields: tuple[str, ...],
        label: str,
    ) -> list[str]:
        section_issues: list[str] = []
        lines = section_text.splitlines()
        if any(line.startswith("## ") for line in lines[1:]):
            section_issues.append(
                f"execution_brief_{label}_nested_heading_forbidden:{chapter_id}"
            )
        allowed_lines = {f"- {field}" for field in fields}
        for line in lines[1:]:
            if not line:
                continue
            if not any(line.startswith(prefix) for prefix in allowed_lines):
                section_issues.append(
                    f"execution_brief_{label}_extra_content:{chapter_id}"
                )
                break
        for field in fields:
            values = inline_values(section_text, (field,))
            key = re.sub(r"[^a-z0-9]+", "_", field.lower()).strip("_")
            if len(values) != 1:
                section_issues.append(
                    f"execution_brief_{label}_field_count_invalid:{chapter_id}:{key}"
                )
            elif field == (
                "Fixed scene-order constraints, or "
                "`None—scene order remains flexible`:"
            ) and not (
                substantive_required(values[0])
                or (values[0] or "").strip().strip("`")
                == "None—scene order remains flexible"
            ):
                section_issues.append(
                    f"execution_brief_{label}_field_empty:{chapter_id}:{key}"
                )
            elif field not in {
                "Writer-authorized prose paths with exact hashes:",
                "Fixed scene-order constraints, or `None—scene order remains flexible`:",
                c_fields[-1],
            } and not substantive_required(values[0]):
                section_issues.append(
                    f"execution_brief_{label}_field_empty:{chapter_id}:{key}"
                )
        return section_issues

    issues.extend(canonical_visible_section_issues(a_text, a_fields, "a"))
    issues.extend(canonical_visible_section_issues(c_text, c_fields, "c"))
    structural_values = inline_values(
        a_text, ("Structural unit and approved range:",)
    )
    if len(structural_values) == 1 and use_v2:
        covering_arcs: list[tuple[int, tuple[int, int]]] = []
        for arc_number, section in arc_sections(
            root / "data" / "10-arc-ledger.md"
        ).items():
            planned_values = inline_values(section, ("Planned range:", "计划范围:"))
            planned_range = (
                parse_chapter_range(planned_values[0])
                if len(planned_values) == 1
                else None
            )
            if (
                planned_range is not None
                and planned_range[0] <= chapter_number <= planned_range[1]
            ):
                covering_arcs.append((arc_number, planned_range))
        if len(covering_arcs) != 1:
            issues.append(
                f"execution_brief_structural_scope_coverage_invalid:{chapter_id}"
            )
        else:
            arc_number, planned_range = covering_arcs[0]
            approval_values = inline_values(
                arc_sections(root / "data" / "10-arc-ledger.md")[arc_number],
                ("Approval state and authority:",),
            )
            if len(approval_values) != 1 or approval_authority_issues(
                approval_values[0] if len(approval_values) == 1 else None,
                issue_prefix="execution_brief_arc",
            ):
                issues.append(f"execution_brief_arc_not_approved:{chapter_id}")
            expected_structural_value = (
                f"A{arc_number:03d} | "
                f"C{planned_range[0]:03d}-C{planned_range[1]:03d}"
            )
            if (structural_values[0] or "").strip() != expected_structural_value:
                issues.append(
                    f"execution_brief_structural_scope_mismatch:{chapter_id}"
                )
            if status_match is not None and (
                status_match.group("arc") != f"A{arc_number:03d}"
                or parse_chapter_range(status_match.group("range")) != planned_range
            ):
                issues.append(f"execution_brief_status_scope_mismatch:{chapter_id}")
    authorized_values = inline_values(
        a_text,
        ("Writer-authorized prose paths with exact hashes:",),
    )
    if len(authorized_values) != 1:
        issues.append(f"execution_brief_authorized_sources_count_invalid:{chapter_id}")
    else:
        authorized_value = (authorized_values[0] or "").strip().strip("`")
        if authorized_value == "NONE—no eligible prior prose":
            if chapter_number != 1:
                issues.append(f"execution_brief_none_authorized_prose_invalid:{chapter_id}")
        else:
            bindings = parse_evidence_bindings(authorized_values[0])
            if bindings is None:
                issues.append(
                    f"execution_brief_{chapter_id}_authorized_sources_evidence_binding_invalid"
                )
            else:
                allowed_path = re.compile(
                    r"(?:chapters/C\d{3,}\.md|drafts/C\d{3,}\.md|"
                    r"(?:chapters|drafts)/history/[A-Za-z0-9._-]+/C\d{3,}\.md)"
                )
                for prose_path, _ in bindings:
                    match = allowed_path.fullmatch(prose_path)
                    if not match:
                        issues.append(
                            f"execution_brief_authorized_path_forbidden:{chapter_id}:{prose_path}"
                        )
                        continue
                    if prose_path == target:
                        issues.append(
                            f"execution_brief_authorized_output_target:{chapter_id}:{prose_path}"
                        )
                    if candidate_location and re.fullmatch(
                        r"(?:chapters|drafts)/C(?P<number>\d{3,})\.md",
                        prose_path,
                    ):
                        source_number_match = re.fullmatch(
                            r"(?:chapters|drafts)/C(?P<number>\d{3,})\.md",
                            prose_path,
                        )
                        assert source_number_match is not None
                        source_number = int(source_number_match.group("number"))
                        candidate_source = root / prose_path
                        live_source = root.parent.parent / prose_path
                        already_live = (
                            candidate_source.is_file()
                            and live_source.is_file()
                            and candidate_source.read_bytes() == live_source.read_bytes()
                        )
                        if source_number >= chapter_number and not already_live:
                            issues.append(
                                "execution_brief_candidate_future_prose_forbidden:"
                                f"{chapter_id}:{prose_path}"
                            )
                issues.extend(
                    evidence_binding_issues(
                        root,
                        authorized_values[0],
                        issue_prefix=f"execution_brief_{chapter_id}_authorized_sources",
                    )
                )
                issues.extend(
                    candidate_history_source_issues(
                        root,
                        bindings,
                        candidate_scope=candidate_scope,
                        candidate_replacement_numbers=(
                            candidate_replacement_numbers
                        ),
                        issue_prefix=(
                            f"execution_brief_{chapter_id}_authorized_sources"
                        ),
                    )
                )

    technique_values = inline_values(c_text, (c_fields[-1],))
    if len(technique_values) == 1:
        technique_value = (technique_values[0] or "").strip().strip("`")
        if technique_value != "None—no additional technique needed":
            cards = technique_value.split(" || ")
            if not (1 <= len(cards) <= 2) or any(
                len(card.split(" | ")) != 6
                or any(
                    not substantive_required(component)
                    for component in card.split(" | ")
                )
                for card in cards
            ):
                issues.append(f"execution_brief_technique_cards_invalid:{chapter_id}")
    return issues, digest


def strict_arc_plan_issues(
    root: Path,
    section: str,
    arc_id: str,
    *,
    evidence_root: Path | None = None,
) -> list[str]:
    """Validate a prospective structural-unit plan without activating optional dimensions."""
    issues: list[str] = []
    fields: tuple[tuple[str, tuple[str, ...], bool], ...] = (
        (
            "central_condition",
            ("Central pressure, inertia, or cumulative condition:",),
            False,
        ),
        ("character_objectives", ("Character objectives:",), True),
        (
            "self_explanations",
            (
                "Present self-explanations, protected self-images or relationship masks, and incompatible desires or values when active:",
            ),
            True,
        ),
        (
            "character_modes",
            (
                "Active character modes and any intended movement, revelation, erosion, or steadfastness:",
            ),
            True,
        ),
        ("opposition", ("Active opposition and counterplay:",), True),
        (
            "social_material_forces",
            ("Active social or material forces, when applicable:",),
            True,
        ),
        ("thematic_test", ("Thematic test:",), True),
        ("relationship_movement", ("Relationship movement:",), True),
        ("genre_promises", ("Genre promises advanced or paid:",), True),
        (
            "reader_return",
            (
                "Reader-return hypothesis and current object of care, uncertainty, appetite, judgment, or immersion:",
            ),
            False,
        ),
        (
            "local_payoff",
            (
                "Promised local payoff, deeper expectation renewed, and acceptable quiet or complete cadence:",
            ),
            False,
        ),
        (
            "strength_cost",
            (
                "Strength-cost circuit; who gains, who bears the cost, its transmission and expected persistence:",
            ),
            True,
        ),
        (
            "promise_relation",
            (
                "Promise-line causal coupling or approved parallel, relay, contrast, or other topology-specific relation:",
            ),
            False,
        ),
        (
            "comparison",
            ("Comparison with the recent two or three comparable units:",),
            False,
        ),
        ("escalation_costs", ("Escalation and persistent costs:",), True),
        ("intended_exit", ("Intended exit state:",), False),
        (
            "authorized_flexibility",
            ("Remaining authorized flexibility inside the selected route:",),
            False,
        ),
        ("forbidden_deviations", ("Forbidden deviations:",), False),
        ("actual_progress", ("Actual progress:",), False),
        (
            "module_movements",
            ("Activated-module movements or references, when applicable:",),
            True,
        ),
        ("evidence", ("Evidence:",), False),
    )
    values_by_key: dict[str, str | None] = {}
    for key, aliases, allow_inactive in fields:
        values = inline_values(section, aliases)
        if len(values) != 1:
            issues.append(f"arc_plan_field_count_invalid:{arc_id}:{key}")
            continue
        values_by_key[key] = values[0]
        valid = (
            substantive_or_inactive(values[0])
            if allow_inactive
            else substantive_required(values[0])
        )
        if not valid:
            issues.append(f"arc_plan_field_empty:{arc_id}:{key}")

    approval_values = inline_values(section, ("Approval state and authority:",))
    if len(approval_values) != 1:
        issues.append(f"arc_plan_approval_count_invalid:{arc_id}")
    else:
        issues.extend(
            f"{issue}:{arc_id}" if issue.startswith("arc_plan_") else issue
            for issue in approval_authority_issues(
                approval_values[0], issue_prefix="arc_plan"
            )
        )

    deep_values = inline_values(
        section, ("Canonical nine-part deep-solution signature:",)
    )
    if len(deep_values) != 1 or not valid_pipe_signature(
        deep_values[0], DEEP_SOLUTION_PARTS
    ):
        issues.append(f"arc_selected_deep_signature_invalid:{arc_id}")
    issues.extend(
        evidence_binding_issues(
            evidence_root or root,
            values_by_key.get("evidence"),
            issue_prefix=f"arc_plan_{arc_id}",
        )
    )
    return issues


def boundary_arc_issues(
    root: Path,
    *,
    arc_id: str,
    section: str,
    planned_range: tuple[int, int],
    working_paths: dict[int, Path],
) -> list[str]:
    issues: list[str] = []
    fields = {
        "required": ("Boundary audit required:",),
        "evidence_location": ("Boundary audit evidence location:",),
        "range_hashes": ("Boundary audit exact range and chapter hashes:",),
        "verdict": ("Boundary audit verdict:",),
        "deep_signature": (
            "Boundary audit canonical nine-part deep-solution signature:",
        ),
        "comparison": ("Boundary audit comparison with recent units:",),
        "consequence_compensation": (
            "Boundary audit consequence and compensation state:",
        ),
        "counterreading": ("Boundary audit enacted counterreading, when active:",),
        "promise_relation": (
            "Boundary audit promise coupling under the declared topology:",
        ),
        "reader_return": ("Boundary audit renewed reader-return evidence:",),
    }
    values_by_key: dict[str, str | None] = {}
    for key, aliases in fields.items():
        values = inline_values(section, aliases)
        if len(values) != 1:
            issues.append(f"arc_boundary_field_count_invalid:{arc_id}:{key}")
            continue
        values_by_key[key] = values[0]

    if (values_by_key.get("required") or "").strip().upper() != "YES":
        issues.append(f"arc_boundary_not_required_yes:{arc_id}")
    if (values_by_key.get("verdict") or "").strip().upper() != "PASS":
        issues.append(f"arc_boundary_not_pass:{arc_id}")
    progress_values = inline_values(section, ("Actual progress:",))
    if len(progress_values) != 1 or re.search(
        r"\b(?:NOT STARTED|PENDING|PROPOSED|IN PROGRESS)\b",
        (progress_values[0] or "") if len(progress_values) == 1 else "",
        re.IGNORECASE,
    ):
        issues.append(f"arc_boundary_progress_not_complete:{arc_id}")

    evidence_location = values_by_key.get("evidence_location")
    if is_placeholder(evidence_location):
        issues.append(f"arc_boundary_evidence_location_empty:{arc_id}")
    elif (evidence_location or "").strip().upper() != "INLINE":
        issues.extend(
            referenced_narrative_scale_report_issues(
                root,
                evidence_location,
                arc_id=arc_id,
                expected_range=planned_range,
                working_paths=working_paths,
            )
        )

    recorded_range, recorded_hashes = parse_boundary_hashes(
        values_by_key.get("range_hashes")
    )
    if recorded_range != planned_range or recorded_hashes is None:
        issues.append(f"arc_boundary_range_or_hash_grammar_invalid:{arc_id}")
    else:
        expected_numbers = list(range(planned_range[0], planned_range[1] + 1))
        if list(recorded_hashes) != expected_numbers:
            issues.append(f"arc_boundary_hash_order_or_coverage_invalid:{arc_id}")
        else:
            for number in expected_numbers:
                path = working_paths[number]
                if recorded_hashes[number] != sha256(path):
                    issues.append(f"arc_boundary_hash_mismatch:{arc_id}:C{number:03d}")

    if not valid_pipe_signature(
        values_by_key.get("deep_signature"), DEEP_SOLUTION_PARTS
    ):
        issues.append(f"arc_boundary_deep_signature_invalid:{arc_id}")
    for key in ("comparison", "promise_relation", "reader_return"):
        if not substantive_required(values_by_key.get(key)):
            issues.append(f"arc_boundary_field_empty:{arc_id}:{key}")
    if not substantive_or_inactive(values_by_key.get("consequence_compensation")):
        issues.append(f"arc_boundary_field_empty:{arc_id}:consequence_compensation")
    if not substantive_or_inactive(values_by_key.get("counterreading")):
        issues.append(f"arc_boundary_field_empty:{arc_id}:counterreading")
    return issues


def referenced_narrative_scale_report_issues(
    root: Path,
    binding_value: str | None,
    *,
    arc_id: str,
    expected_range: tuple[int, int],
    working_paths: dict[int, Path],
    require_matching_arc_identity: bool = True,
    allowed_scales: set[str] | None = None,
    require_exact_range: bool = False,
    required_identity: str | None = None,
    report_kind: str = "narrative",
    issue_namespace: str = "arc_boundary_scale_report",
) -> list[str]:
    """Validate a hash-bound narrative or continuity scale report."""
    if report_kind not in {"narrative", "continuity"}:
        raise ValueError(f"unsupported scale report kind: {report_kind}")
    prefix = f"{issue_namespace}:{arc_id}"
    bindings = parse_evidence_bindings(binding_value)
    if bindings is None or len(bindings) != 1:
        return [f"{prefix}_binding_invalid"]
    relative, _ = bindings[0]
    issues = evidence_binding_issues(root, binding_value, issue_prefix=prefix)
    if not relative.startswith("reviews/"):
        issues.append(f"{prefix}_outside_reviews:{relative}")
        return issues
    if relative.startswith("reviews/history/"):
        issues.append(f"{prefix}_history_report_not_current:{relative}")
    report_path = root / relative
    try:
        report_path.resolve().relative_to(root.resolve())
    except ValueError:
        return issues + [f"{prefix}_outside_project:{relative}"]
    if report_path.is_symlink() or not report_path.is_file():
        issues.append(f"{prefix}_not_regular_file:{relative}")
        return issues
    try:
        report = read_utf8(report_path)
    except UnicodeDecodeError:
        return issues + [f"{prefix}_not_utf8:{relative}"]

    first_line = report.splitlines()[0] if report.splitlines() else ""
    title = re.fullmatch(
        rf"# (?P<identity>A\d{{3,}}|V\d{{3,}}|BOOK) {report_kind} audit",
        first_line,
    )
    if title is None:
        issues.append(f"{prefix}_title_invalid")
        identity = None
    else:
        identity = title.group("identity")

    source_heading = (
        "## Sources and constitution route"
        if report_kind == "narrative"
        else "## Sources, hashes, and verified range"
    )
    evidence_label = (
        "Exact chapter and text evidence, including counterevidence:"
        if report_kind == "narrative"
        else "Exact chapter and project-file evidence:"
    )
    open_heading = (
        "## Open design or author decisions"
        if report_kind == "narrative"
        else "## Unresolved authority or source blockers"
    )
    expected_headings = (
        source_heading,
        "## Required dimensions",
        open_heading,
    )
    first_heading_position = report.find(source_heading)
    header_verdicts = (
        "PASS|REVISE|AUTHOR_DECISION_REQUIRED|RECALIBRATE"
        if report_kind == "narrative"
        else "PASS|REVISE|BLOCKED|AUTHOR_DECISION_REQUIRED"
    )
    header_schema = re.compile(
        rf"# (?:A\d{{3,}}|V\d{{3,}}|BOOK) {report_kind} audit\n"
        rf"Scale: (?:STRUCTURAL_UNIT|LONG-ARC_OR_VOLUME|WHOLE-BOOK)\n"
        rf"Range: C\d{{3,}}-C\d{{3,}}\n"
        rf"Verdict: (?:{header_verdicts})\n\n"
    )
    if (
        first_heading_position < 0
        or header_schema.fullmatch(report[:first_heading_position]) is None
    ):
        issues.append(f"{prefix}_header_schema_invalid")

    scale_values = inline_values(report, ("Scale:",))
    range_values = inline_values(report, ("Range:",))
    verdicts = [match.group("verdict").upper() for match in VERDICT_RE.finditer(report)]
    scale = (scale_values[0] or "").strip().upper() if len(scale_values) == 1 else None
    report_range = parse_chapter_range(range_values[0]) if len(range_values) == 1 else None
    if len(scale_values) != 1:
        issues.append(f"{prefix}_scale_count_invalid")
    if len(range_values) != 1 or report_range is None:
        issues.append(f"{prefix}_range_invalid")
    if len(verdicts) != 1 or verdicts[0] != "PASS":
        issues.append(f"{prefix}_not_pass")

    identity_scale = (
        "STRUCTURAL_UNIT"
        if identity and identity.startswith("A")
        else "LONG-ARC_OR_VOLUME"
        if identity and identity.startswith("V")
        else "WHOLE-BOOK"
        if identity == "BOOK"
        else None
    )
    if identity_scale is not None and scale != identity_scale:
        issues.append(f"{prefix}_identity_or_scale_mismatch")
    if require_matching_arc_identity and identity and identity.startswith("A"):
        if identity != arc_id:
            issues.append(f"{prefix}_identity_or_scale_mismatch")
    if required_identity is not None and identity != required_identity:
        issues.append(f"{prefix}_identity_mismatch")
    if allowed_scales is not None and scale not in allowed_scales:
        issues.append(f"{prefix}_scale_not_allowed_for_freeze")
    if require_exact_range or (
        require_matching_arc_identity and identity and identity.startswith("A")
    ):
        if report_range != expected_range:
            issues.append(f"{prefix}_range_mismatch")
    elif report_range is None or not (
        report_range[0] <= expected_range[0]
        and report_range[1] >= expected_range[1]
    ):
        issues.append(f"{prefix}_range_does_not_cover_scope")

    actual_headings = re.findall(r"(?m)^##\s+[^\r\n]+\s*$", report)
    if actual_headings != list(expected_headings):
        return issues + [f"{prefix}_heading_schema_invalid"]
    matches = [
        re.search(rf"(?m)^{re.escape(heading)}\s*$", report)
        for heading in expected_headings
    ]
    assert all(match is not None for match in matches)
    source_body = report[matches[0].end():matches[1].start()].strip()
    source_schema = re.compile(
        r"- Verified range and chapter hashes: [^\r\n]+"
        r"(?:\n- Supporting source bindings, when needed: [^\r\n]+)?"
    )
    if source_schema.fullmatch(source_body) is None:
        issues.append(f"{prefix}_sources_section_schema_invalid")
    range_hash_values = inline_values(
        source_body, ("Verified range and chapter hashes:",)
    )
    if len(range_hash_values) != 1:
        issues.append(f"{prefix}_range_hash_field_invalid")
    else:
        bound_range, bound_hashes = parse_boundary_hashes(range_hash_values[0])
        if bound_range != report_range or bound_hashes is None:
            issues.append(f"{prefix}_range_hash_grammar_invalid")
        else:
            expected_numbers = list(range(bound_range[0], bound_range[1] + 1))
            if list(bound_hashes) != expected_numbers:
                issues.append(f"{prefix}_range_hash_coverage_invalid")
            else:
                for number in expected_numbers:
                    text_path = working_paths.get(number)
                    if text_path is None:
                        issues.append(f"{prefix}_chapter_not_found:C{number:03d}")
                    elif bound_hashes[number] != sha256(text_path):
                        issues.append(f"{prefix}_chapter_hash_mismatch:C{number:03d}")
    supporting_values = inline_values(
        source_body, ("Supporting source bindings, when needed:",)
    )
    if len(supporting_values) > 1:
        issues.append(f"{prefix}_supporting_sources_count_invalid")
    elif len(supporting_values) == 1:
        issues.extend(
            evidence_binding_issues(
                root,
                supporting_values[0],
                issue_prefix=f"{prefix}_supporting_sources",
            )
        )
        supporting_bindings = parse_evidence_bindings(supporting_values[0])
        forbidden_supporting = {
            relative,
            NAVIGATION_FILENAME,
            "data/08-archive-waterline.md",
            "data/10-arc-ledger.md",
            "drafts/00-draft-state.md",
        }
        if supporting_bindings is not None:
            for supporting_path, _ in supporting_bindings:
                if supporting_path in forbidden_supporting:
                    issues.append(
                        f"{prefix}_supporting_source_forbidden:{supporting_path}"
                    )

    dimensions_body = report[matches[1].end():matches[2].start()].strip()
    dimension_pattern = re.compile(
        r"- (?P<dimension>[^\r\n:][^\r\n]*)\n"
        r"  - Conclusion: (?P<conclusion>[^\r\n]+)\n"
        rf"  - {re.escape(evidence_label)} (?P<evidence>[^\r\n]+)\n"
        r"  - Impact at this scale: (?P<impact>[^\r\n]+)\n"
        r"  - Minimum correction: (?P<correction>[^\r\n]+)"
    )
    dimension_matches = list(dimension_pattern.finditer(dimensions_body))
    if (
        not dimension_matches
        or "\n".join(match.group(0) for match in dimension_matches)
        != dimensions_body
        or any(
            not substantive_review_field(match.group(group))
            for match in dimension_matches
            for group in ("dimension", "conclusion", "evidence", "impact", "correction")
        )
        or any(
            not pass_compatible_review_field(match.group(group))
            for match in dimension_matches
            for group in ("conclusion", "impact")
        )
        or any(
            not checked_none_correction(match.group("correction"))
            for match in dimension_matches
        )
    ):
        issues.append(f"{prefix}_required_dimensions_invalid")

    open_body = report[matches[2].end():].strip()
    open_lines = [line.strip() for line in open_body.splitlines() if line.strip()]
    checked_none_pattern = (
        r"- None\s*(?:—|–|-)\s*checked [^\r\n]{8,} and "
        r"no open author decision remains"
        if report_kind == "narrative"
        else r"- None\s*(?:—|–|-)\s*checked [^\r\n]{8,} and "
        r"no unresolved (?:authority or source )?blocker remains"
    )
    checked_none = bool(
        len(open_lines) == 1
        and re.fullmatch(checked_none_pattern, open_lines[0], re.IGNORECASE)
        and pass_compatible_review_field(open_lines[0].removeprefix("- "))
    )
    if not checked_none:
        issues.append(f"{prefix}_open_decisions_invalid")
    return issues


def continuity_report_structure_issues(
    report: str,
    *,
    expected_mode: str,
    expected_prior: int,
    issue_prefix: str,
) -> tuple[list[str], str | None]:
    """Validate the complete common audit shape and return its previous link."""
    issues: list[str] = []
    mode_values = inline_values(report, ("Audit mode:",))
    if len(mode_values) != 1 or (mode_values[0] or "").strip().upper() != expected_mode:
        issues.append(f"{issue_prefix}_mode_invalid")
    prior_values = inline_values(report, ("Prior audited waterline:",))
    if len(prior_values) != 1 or parse_waterline_id(prior_values[0]) != expected_prior:
        issues.append(f"{issue_prefix}_prior_waterline_mismatch")

    detail_fields = {
        "previous_chain_link": (
            "Prior audit path, report SHA-256, through chapter, and verdict, or `None—first interval from C000`:",
            "Prior audit path, report SHA-256, through chapter, and verdict, or None—first interval from C000:",
        ),
        "boundary_context": ("Preceding three to five chapters and hashes:",),
        "expanded_sources": (
            "Exact chapters, project entries, hashes, and reason each was reopened:",
        ),
        "global_state": (
            "Manifest, waterline, factual ledgers, current state, foreshadowing, continuity decisions, numbering, and replacement history:",
        ),
        "findings": (
            "Conclusion — exact evidence — impact — minimum correction:",
        ),
    }
    previous: str | None = None
    for key, aliases in detail_fields.items():
        values = inline_values(report, aliases)
        if len(values) != 1:
            issues.append(f"{issue_prefix}_field_count_invalid:{key}")
            continue
        value = values[0]
        if key == "previous_chain_link" and expected_prior == 0:
            if not re.fullmatch(
                r"(?is)None\s*(?:—|–|-)\s*first interval from C000",
                (value or "").strip().strip("`"),
            ):
                issues.append(f"{issue_prefix}_first_link_invalid")
            else:
                previous = value
        elif key == "findings" and not four_part_review_finding(value):
            issues.append(f"{issue_prefix}_findings_invalid")
        elif key != "findings" and not substantive_required(value):
            issues.append(f"{issue_prefix}_field_empty:{key}")
        elif key == "previous_chain_link":
            previous = value
    return issues, previous


def legacy_root_scale_issues(
    root: Path,
    report: str,
    *,
    expected_end: int,
    issue_prefix: str,
    verify_mutable_fingerprint: bool = True,
    candidate_replacement_numbers: set[int] | None = None,
) -> list[str]:
    """Require the full-prefix scale evidence that makes a migration root credible."""
    issues: list[str] = []
    common_headings = (
        "## Previous chain link",
        "## Boundary context",
        "## Expanded earlier sources and open obligations",
        "## Global state checks",
        "## Findings",
    )
    scale_headings = (
        "## Sources, hashes, and verified range",
        "## Required dimensions",
        "## Unresolved authority or source blockers",
    )
    headings = common_headings + scale_headings
    heading_matches: dict[str, re.Match[str]] = {}
    for heading in headings:
        matches = list(re.finditer(rf"(?m)^{re.escape(heading)}\s*$", report))
        if len(matches) != 1:
            issues.append(f"{issue_prefix}_heading_count_invalid:{heading[3:]}")
        else:
            heading_matches[heading] = matches[0]
    if len(heading_matches) == len(headings):
        positions = [heading_matches[heading].start() for heading in headings]
        if positions != sorted(positions):
            issues.append(f"{issue_prefix}_heading_order_invalid")
        actual_h2 = re.findall(r"(?m)^##\s+[^\r\n]+\s*$", report)
        if actual_h2 != list(headings):
            issues.append(f"{issue_prefix}_heading_schema_invalid")
        for index, heading in enumerate(scale_headings):
            start = heading_matches[heading].end()
            end = (
                heading_matches[scale_headings[index + 1]].start()
                if index + 1 < len(scale_headings)
                else len(report)
            )
            body = report[start:end].strip()
            if is_placeholder(body) or len(body) < 3:
                issues.append(
                    f"{issue_prefix}_scale_section_empty:{heading[3:]}"
                )

    first_line = report.splitlines()[0] if report.splitlines() else ""
    if first_line != "# Legacy-root continuity audit":
        issues.append(f"{issue_prefix}_title_invalid")

    ordered_fields = (
        "Audit mode:",
        "Prior audited waterline:",
        "Range:",
        "Verdict:",
        "Prior audit path, report SHA-256, through chapter, and verdict, or `None—first interval from C000`:",
        "Preceding three to five chapters and hashes:",
        "Exact chapters, project entries, hashes, and reason each was reopened:",
        "Manifest, waterline, factual ledgers, current state, foreshadowing, continuity decisions, numbering, and replacement history:",
        "Conclusion — exact evidence — impact — minimum correction:",
        "Verified range and coverage:",
        "Verified source bindings:",
    )
    ordered_positions: list[int] = []
    for field in ordered_fields:
        matches = list(
            re.finditer(
                rf"(?m)^\s*(?:[-*]\s*)?{re.escape(field)}",
                report,
            )
        )
        if len(matches) == 1:
            ordered_positions.append(matches[0].start())
        else:
            issues.append(
                f"{issue_prefix}_ordered_field_count_invalid:"
                + re.sub(r"[^a-z0-9]+", "_", field.lower()).strip("_")
            )
    if len(ordered_positions) == len(ordered_fields) and ordered_positions != sorted(
        ordered_positions
    ):
        issues.append(f"{issue_prefix}_field_order_invalid")

    exact_range = f"C001-C{expected_end:03d}"
    report_ranges = re.findall(r"(?m)^Range: ([^\r\n]+)$", report)
    range_values = re.findall(
        r"(?m)^- Verified range and coverage: ([^\r\n]+)$", report
    )
    if (
        len(report_ranges) != 1
        or report_ranges[0] != exact_range
        or len(range_values) != 1
        or range_values[0] != exact_range
    ):
        issues.append(f"{issue_prefix}_verified_range_mismatch")

    source_values = inline_values(report, ("Verified source bindings:",))
    if len(source_values) != 1:
        issues.append(f"{issue_prefix}_verified_sources_count_invalid")
    else:
        bindings = parse_evidence_bindings(source_values[0])
        expected_paths = [
            *(f"chapters/C{number:03d}.md" for number in range(1, expected_end + 1)),
            "manifest/chapter-hashes.sha256",
            *(f"data/{name}" for name in REQUIRED_DATA_FILES[:8]),
        ]
        if bindings is None or [path for path, _ in bindings] != expected_paths:
            issues.append(f"{issue_prefix}_verified_sources_schema_invalid")
        elif verify_mutable_fingerprint:
            issues.extend(
                evidence_binding_issues(
                    root,
                    source_values[0],
                    issue_prefix=f"{issue_prefix}_verified_sources",
                )
            )
        else:
            # After later chapters exist, manifests and ledgers evolve.  A
            # legacy prose byte may change only through the formal replacement
            # chain, whose qualified history preserves the root-bound version.
            waterline_path = root / "data" / "08-archive-waterline.md"
            try:
                waterline_text = (
                    read_utf8(waterline_path) if waterline_path.is_file() else ""
                )
            except UnicodeDecodeError:
                waterline_text = ""
            replacement_records, _ = parse_replacement_records(waterline_text)
            approved_old_sources: dict[int, set[str]] = defaultdict(set)
            for record in replacement_records:
                number = int(record["chapter"])
                history_path = root / str(record["history"])
                if (
                    history_path.is_file()
                    and not history_path.is_symlink()
                    and sha256(history_path) == str(record["old"])
                ):
                    approved_old_sources[number].add(str(record["old"]))
            candidate_location = (
                root.name == "current-candidate" and root.parent.name == "staging"
            )
            for number, (relative, digest) in enumerate(
                bindings[:expected_end], start=1
            ):
                current = root / relative
                if current.is_file() and sha256(current) == digest:
                    continue
                replacement_preserves_root = digest in approved_old_sources.get(
                    number, set()
                )
                candidate_old_base = False
                if (
                    candidate_location
                    and candidate_replacement_numbers is not None
                    and number in candidate_replacement_numbers
                ):
                    history_root = root / "chapters" / "history"
                    live_chapter = root.parent.parent / relative
                    candidate_chapter = root / relative
                    candidate_old_base = (
                        live_chapter.is_file()
                        and candidate_chapter.is_file()
                        and live_chapter.read_bytes() != candidate_chapter.read_bytes()
                        and sha256(live_chapter) == digest
                        and history_root.is_dir()
                        and any(
                            path.is_file()
                            and not path.is_symlink()
                            and path.read_bytes() == live_chapter.read_bytes()
                            for path in history_root.glob(f"*/C{number:03d}.md")
                        )
                    )
                if not (replacement_preserves_root or candidate_old_base):
                    issues.append(
                        f"{issue_prefix}_verified_legacy_chapters_evidence_hash_mismatch:"
                        f"{relative}"
                    )

    if len(heading_matches) == len(headings):
        sources_body = report[
            heading_matches[scale_headings[0]].end():
            heading_matches[scale_headings[1]].start()
        ].strip()
        expected_source_prefixes = (
            "- Verified range and coverage:",
            "- Verified source bindings:",
        )
        source_lines = sources_body.splitlines()
        if (
            len(source_lines) != 2
            or any(
                not line.startswith(prefix)
                for line, prefix in zip(source_lines, expected_source_prefixes)
            )
        ):
            issues.append(f"{issue_prefix}_sources_section_schema_invalid")

        dimensions_body = report[
            heading_matches[scale_headings[1]].end():
            heading_matches[scale_headings[2]].start()
        ].strip()
        dimension_pattern = re.compile(
            r"- (?P<dimension>[^\r\n:][^\r\n]*)\n"
            r"  - Conclusion: (?P<conclusion>[^\r\n]+)\n"
            r"  - Exact chapter and project-file evidence: (?P<evidence>[^\r\n]+)\n"
            r"  - Impact at this scale: (?P<impact>[^\r\n]+)\n"
            r"  - Minimum correction: (?P<correction>[^\r\n]+)"
        )
        dimension_matches = list(dimension_pattern.finditer(dimensions_body))
        reconstructed_dimensions = "\n".join(
            match.group(0) for match in dimension_matches
        )
        if (
            not dimension_matches
            or reconstructed_dimensions != dimensions_body
            or any(
                not substantive_review_field(match.group(group))
                for match in dimension_matches
                for group in (
                    "dimension",
                    "conclusion",
                    "evidence",
                    "impact",
                    "correction",
                )
            )
            or any(
                not pass_compatible_review_field(match.group(group))
                for match in dimension_matches
                for group in ("conclusion", "impact")
            )
            or any(
                not checked_none_correction(match.group("correction"))
                for match in dimension_matches
            )
        ):
            issues.append(f"{issue_prefix}_required_dimensions_schema_invalid")

        unresolved_body = report[heading_matches[scale_headings[2]].end():].strip()
        unresolved_values = inline_values(
            unresolved_body,
            (
                "Conclusion and exact evidence, or substantive confirmation that no blocker remains:",
            ),
        )
        expected_clear = (
            "None—checked the complete bound range and no unresolved "
            "authority or source blocker remains"
        )
        if (
            len(unresolved_body.splitlines()) != 1
            or len(unresolved_values) != 1
            or (unresolved_values[0] or "").strip().strip("`") != expected_clear
        ):
            issues.append(f"{issue_prefix}_unresolved_blockers_schema_invalid")
    return issues


def continuity_audit_chain_issues(
    root: Path,
    *,
    link_value: str,
    expected_through: int,
    interval: int,
    allowed_legacy_root_through: int | None,
    candidate_replacement_numbers: set[int] | None = None,
    seen: set[str] | None = None,
) -> list[str]:
    """Verify a prior-audit link through incremental nodes to C000 or a legacy root."""
    issues: list[str] = []
    seen_paths = set() if seen is None else seen
    link_match = re.fullmatch(
        r"(?is)`?reviews/AUDIT-C(?P<start>\d{3,})-C(?P<end>\d{3,})-continuity\.md`?"
        r"\s+(?:—|–|-)\s+`?(?P<hash>[0-9a-f]{64})`?"
        r"\s+(?:—|–|-)\s+C(?P<through>\d{3,})"
        r"\s+(?:—|–|-)\s+PASS",
        link_value.strip(),
    )
    if not link_match:
        return [f"continuity_audit_chain_link_invalid:C{expected_through:03d}"]

    start = int(link_match.group("start"))
    end = int(link_match.group("end"))
    linked_through = int(link_match.group("through"))
    relative = f"reviews/AUDIT-C{start:03d}-C{end:03d}-continuity.md"
    if end != expected_through:
        issues.append(
            "continuity_audit_chain_link_through_mismatch:"
            f"expected_C{expected_through:03d}"
        )
    if linked_through != expected_through or linked_through != end:
        issues.append(
            "continuity_audit_chain_explicit_through_mismatch:"
            f"expected_C{expected_through:03d}"
        )
    if relative in seen_paths:
        return issues + [f"continuity_audit_chain_cycle:{relative}"]
    seen_paths.add(relative)

    report_path = (root / relative).resolve()
    try:
        report_path.relative_to(root)
    except ValueError:
        return issues + [f"continuity_audit_chain_path_outside_project:{relative}"]
    if not report_path.is_file():
        return issues + [f"continuity_audit_chain_report_not_found:{relative}"]
    if sha256(report_path) != link_match.group("hash").lower():
        issues.append(f"continuity_audit_chain_report_hash_mismatch:{relative}")

    try:
        report = read_utf8(report_path)
    except UnicodeDecodeError:
        return issues + [f"continuity_audit_chain_report_not_utf8:{relative}"]
    verdicts = [match.group("verdict").upper() for match in VERDICT_RE.finditer(report)]
    if len(verdicts) != 1 or verdicts[0] != "PASS":
        issues.append(f"continuity_audit_chain_report_not_pass:{relative}")
    range_values = inline_values(report, ("Range:", "审核范围:"))
    report_range = parse_chapter_range(range_values[0]) if len(range_values) == 1 else None
    if len(range_values) != 1 or report_range != (start, end):
        issues.append(f"continuity_audit_chain_report_range_mismatch:{relative}")

    audit_modes = inline_values(report, ("Audit mode:",))
    if len(audit_modes) == 1 and (audit_modes[0] or "").strip().upper() == "LEGACY-ROOT":
        if start != 1:
            issues.append(f"continuity_audit_legacy_root_not_full_prefix:{relative}")
        if allowed_legacy_root_through is None or end != allowed_legacy_root_through:
            issues.append(f"continuity_audit_legacy_root_not_allowed:{relative}")
        shape_issues, _ = continuity_report_structure_issues(
            report,
            expected_mode="LEGACY-ROOT",
            expected_prior=0,
            issue_prefix=f"continuity_audit_chain:{relative}",
        )
        issues.extend(shape_issues)
        issues.extend(
            legacy_root_scale_issues(
                root,
                report,
                expected_end=end,
                issue_prefix=f"continuity_audit_chain:{relative}",
                verify_mutable_fingerprint=False,
                candidate_replacement_numbers=candidate_replacement_numbers,
            )
        )
        return issues
    if len(audit_modes) != 1 or (audit_modes[0] or "").strip().upper() != "INCREMENTAL":
        return issues + [f"continuity_audit_chain_mode_invalid:{relative}"]

    prior_values = inline_values(report, ("Prior audited waterline:",))
    prior = parse_waterline_id(prior_values[0]) if len(prior_values) == 1 else None
    if prior is None or prior != start - 1:
        return issues + [f"continuity_audit_chain_prior_mismatch:{relative}"]
    if interval < 1 or end - prior != interval:
        issues.append(f"continuity_audit_chain_interval_mismatch:{relative}")
    shape_issues, previous_value = continuity_report_structure_issues(
        report,
        expected_mode="INCREMENTAL",
        expected_prior=prior,
        issue_prefix=f"continuity_audit_chain:{relative}",
    )
    issues.extend(shape_issues)
    previous = previous_value or ""
    if prior == 0:
        if allowed_legacy_root_through is not None:
            issues.append("continuity_audit_chain_terminated_before_legacy_root")
        return issues
    if not previous:
        return issues
    issues.extend(
        continuity_audit_chain_issues(
            root,
            link_value=previous,
            expected_through=prior,
            interval=interval,
            allowed_legacy_root_through=allowed_legacy_root_through,
            candidate_replacement_numbers=candidate_replacement_numbers,
            seen=seen_paths,
        )
    )
    return issues


def latest_continuity_audit_issues(
    root: Path,
    *,
    waterline_text: str,
    last_working_chapter: int,
    working_frontier: int | None = None,
    interval: int,
    narrative_execution_gate_effective_from: int | None,
    initialize_legacy_root: bool = False,
    candidate_replacement_numbers: set[int] | None = None,
) -> tuple[list[str], list[str]]:
    """Validate the latest incremental audit and allow one migration full-prefix root."""
    issues: list[str] = []
    warnings: list[str] = []
    if interval < 1:
        return ["invalid_continuity_audit_interval"], warnings
    audit_path_value = named_value(waterline_text, "latest_required_continuity_audit")
    audit_hash_value = named_value(
        waterline_text, "latest_required_continuity_audit_sha256"
    )
    audit_base_value = named_value(
        waterline_text, "latest_required_continuity_audit_base"
    )
    audit_through_value = named_value(
        waterline_text, "latest_required_continuity_audit_through"
    )
    audit_verdict = named_value(
        waterline_text, "latest_required_continuity_audit_verdict"
    )
    supplied = any(
        value is not None
        for value in (
            audit_path_value,
            audit_hash_value,
            audit_base_value,
            audit_through_value,
            audit_verdict,
        )
    )
    migration_frontier = max(
        last_working_chapter,
        working_frontier if working_frontier is not None else last_working_chapter,
    )
    migration_root_required = (
        narrative_execution_gate_effective_from is not None
        and narrative_execution_gate_effective_from > 1
        and migration_frontier >= narrative_execution_gate_effective_from - 1
    )
    allowed_legacy_root_through = (
        narrative_execution_gate_effective_from - 1
        if narrative_execution_gate_effective_from is not None
        and narrative_execution_gate_effective_from > 1
        else None
    )
    attestation_value = named_value(
        waterline_text, "legacy_root_initial_validation"
    )
    if allowed_legacy_root_through is None and attestation_value is not None:
        issues.append("legacy_root_attestation_without_root")
    if initialize_legacy_root and (
        not migration_root_required or attestation_value is not None
    ):
        issues.append("legacy_root_initialization_not_applicable")
    if (
        initialize_legacy_root
        and allowed_legacy_root_through is not None
        and last_working_chapter != allowed_legacy_root_through
    ):
        issues.append("legacy_root_initialization_not_at_canonical_boundary")
    if migration_root_required and allowed_legacy_root_through is not None:
        if attestation_value is None and initialize_legacy_root:
            attestation = None
        else:
            attestation = re.fullmatch(
                r"(?P<path>reviews/AUDIT-C001-C(?P<end>\d{3,})-continuity\.md)"
                r"@(?P<hash>[0-9a-f]{64}) — verified-on=(?P<date>\d{4}-\d{2}-\d{2})",
                (attestation_value or "").strip().strip("`"),
            )
        expected_root_path = (
            f"reviews/AUDIT-C001-C{allowed_legacy_root_through:03d}-continuity.md"
        )
        if attestation_value is None and initialize_legacy_root:
            warnings.append("legacy_root_initialization_requires_attestation")
            pass
        elif (
            attestation is None
            or attestation.group("path") != expected_root_path
            or int(attestation.group("end")) != allowed_legacy_root_through
            or not valid_iso_date(attestation.group("date") if attestation else None)
        ):
            issues.append("legacy_root_initial_validation_invalid")
        else:
            attested_root = root / attestation.group("path")
            if not attested_root.is_file():
                issues.append("legacy_root_initial_validation_report_not_found")
            elif sha256(attested_root) != attestation.group("hash"):
                issues.append("legacy_root_initial_validation_hash_mismatch")
            else:
                issues.extend(
                    continuity_audit_chain_issues(
                        root,
                        link_value=(
                            f"{attestation.group('path')} — "
                            f"{attestation.group('hash')} — "
                            f"C{allowed_legacy_root_through:03d} — PASS"
                        ),
                        expected_through=allowed_legacy_root_through,
                        interval=interval,
                        allowed_legacy_root_through=allowed_legacy_root_through,
                        candidate_replacement_numbers=candidate_replacement_numbers,
                    )
                )
    audit_due_without_root = last_working_chapter >= interval or migration_root_required
    if not supplied and not audit_due_without_root:
        return issues, warnings

    audit_through = parse_waterline_id(audit_through_value)
    if audit_through is None or audit_through < 1:
        issues.append("missing_or_invalid_required_continuity_audit_through")
        return issues, warnings
    if audit_through > last_working_chapter:
        issues.append("required_continuity_audit_beyond_working_range")
    elif last_working_chapter - audit_through >= interval:
        issues.append(
            "required_continuity_audit_overdue:"
            f"next_due_C{audit_through + interval:03d}"
        )

    if (audit_verdict or "").strip().upper() != "PASS":
        issues.append("required_continuity_audit_not_pass")
    if is_placeholder(audit_path_value):
        issues.append("missing_required_continuity_audit_path")
        return issues, warnings
    if not re.fullmatch(r"[0-9a-f]{64}", audit_hash_value or ""):
        issues.append("missing_or_invalid_required_continuity_audit_sha256")

    audit_base = parse_waterline_id(audit_base_value)
    legacy_full_prefix = (
        audit_base_value is None
        and allowed_legacy_root_through is not None
        and audit_through == allowed_legacy_root_through
    )
    if audit_base_value is None and not legacy_full_prefix:
        issues.append("missing_required_continuity_audit_base")
        if allowed_legacy_root_through != audit_through:
            issues.append("required_continuity_audit_legacy_root_not_at_gate_boundary")
    elif audit_base_value is not None and audit_base is None:
        issues.append("required_continuity_audit_base_invalid")
    elif audit_base is not None and audit_through - audit_base != interval:
        issues.append(
            "required_continuity_audit_interval_mismatch:"
            f"C{audit_base:03d}-C{audit_through:03d}"
        )

    if legacy_full_prefix:
        expected_audit_relative = (
            f"reviews/AUDIT-C001-C{audit_through:03d}-continuity.md"
        )
        expected_report_range = (1, audit_through)
        warnings.append(
            f"legacy_full_prefix_audit_chain_root:C{audit_through:03d}"
        )
    elif audit_base is not None:
        expected_audit_relative = (
            f"reviews/AUDIT-C{audit_base + 1:03d}-"
            f"C{audit_through:03d}-continuity.md"
        )
        expected_report_range = (audit_base + 1, audit_through)
    else:
        return issues, warnings

    normalized_audit_value = (
        (audit_path_value or "").replace("\\", "/").removeprefix("./")
    )
    if normalized_audit_value != expected_audit_relative:
        issues.append("required_continuity_audit_path_mismatch")
    audit_path = (root / normalized_audit_value).resolve()
    try:
        audit_path.relative_to(root)
    except ValueError:
        return issues + ["required_continuity_audit_outside_project"], warnings
    if not audit_path.is_file():
        return issues + ["required_continuity_audit_not_found"], warnings
    if audit_hash_value and sha256(audit_path) != audit_hash_value.lower():
        issues.append("required_continuity_audit_hash_mismatch")
    try:
        audit_report = read_utf8(audit_path)
    except UnicodeDecodeError:
        return issues + ["required_continuity_audit_not_utf8"], warnings

    audit_verdicts = [
        match.group("verdict").upper()
        for match in VERDICT_RE.finditer(audit_report)
    ]
    if len(audit_verdicts) != 1 or audit_verdicts[0] != "PASS":
        issues.append("required_continuity_audit_report_not_pass")
    range_values = inline_values(audit_report, ("Range:", "审核范围:"))
    report_range = parse_chapter_range(range_values[0]) if len(range_values) == 1 else None
    if len(range_values) != 1 or report_range != expected_report_range:
        issues.append("required_continuity_audit_report_range_mismatch")
    if legacy_full_prefix:
        shape_issues, _ = continuity_report_structure_issues(
            audit_report,
            expected_mode="LEGACY-ROOT",
            expected_prior=0,
            issue_prefix="required_continuity_audit",
        )
        issues.extend(shape_issues)
        issues.extend(
            legacy_root_scale_issues(
                root,
                audit_report,
                expected_end=audit_through,
                issue_prefix="required_continuity_audit",
                verify_mutable_fingerprint=initialize_legacy_root,
                candidate_replacement_numbers=candidate_replacement_numbers,
            )
        )
        return issues, warnings

    assert audit_base is not None
    shape_issues, previous_value = continuity_report_structure_issues(
        audit_report,
        expected_mode="INCREMENTAL",
        expected_prior=audit_base,
        issue_prefix="required_continuity_audit",
    )
    issues.extend(shape_issues)
    previous_link = previous_value or ""
    if audit_base is not None and audit_base > 0 and previous_link:
        issues.extend(
            continuity_audit_chain_issues(
                root,
                link_value=previous_link,
                expected_through=audit_base,
                interval=interval,
                allowed_legacy_root_through=allowed_legacy_root_through,
                candidate_replacement_numbers=candidate_replacement_numbers,
            )
        )
    return issues, warnings


def parse_boundary_hashes(value: str | None) -> tuple[tuple[int, int] | None, dict[int, str] | None]:
    if value is None or "|" not in value:
        return None, None
    range_part, entries_part = value.split("|", 1)
    chapter_range = parse_chapter_range(range_part.strip())
    if chapter_range is None:
        return None, None
    entries: dict[int, str] = {}
    tokens = [token.strip() for token in entries_part.split(";") if token.strip()]
    for token in tokens:
        match = re.fullmatch(r"C(\d{3,})\s*=\s*([0-9a-f]{64})", token)
        if not match:
            return chapter_range, None
        number = int(match.group(1))
        if number in entries:
            return chapter_range, None
        entries[number] = match.group(2)
    return chapter_range, entries


def parse_waterline_id(value: str | None) -> int | None:
    if value is None:
        return None
    match = re.fullmatch(r"C(000|00[1-9]|0[1-9]\d|[1-9]\d{2,})", value.strip(), re.IGNORECASE)
    return int(match.group(1)) if match else None


def parse_workflow_gate_baseline(value: str | None) -> dict[str, str | int] | None:
    if value is None:
        return None
    match = WORKFLOW_GATE_BASELINE_RE.fullmatch(value.strip().strip("`"))
    if not match or not valid_iso_date(match.group("recorded_on")):
        return None
    return {
        "reader_basis": match.group("reader_basis").lower(),
        "reader_chapter": int(match.group("reader_chapter")),
        "narrative_basis": match.group("narrative_basis").lower(),
        "narrative_chapter": int(match.group("narrative_chapter")),
        "recorded_on": match.group("recorded_on"),
    }


def parse_adopted_chapters(value: str | None) -> set[int] | None:
    """Parse the exact monotonic pre-gate current-workflow adoption marker."""
    if value is None:
        return None
    normalized = value.strip().strip("`")
    if normalized == "NONE":
        return set()
    if not re.fullmatch(r"C\d{3,}(?:,C\d{3,})*", normalized):
        return None
    numbers = [int(token[1:]) for token in normalized.split(",")]
    if any(number < 1 for number in numbers):
        return None
    if numbers != sorted(set(numbers)):
        return None
    return set(numbers)


def legacy_v1_compatibility_allowed(
    chapter_number: int,
    legacy_inventory: set[int],
    adopted_numbers: set[int],
) -> bool:
    """Allow V1 only while an inventoried historical chapter remains unadopted."""
    return chapter_number in legacy_inventory and chapter_number not in adopted_numbers


def parse_replacement_records(text: str) -> tuple[list[dict[str, object]], list[str]]:
    """Parse append-only approved replacement records in their exact grammar."""
    records: list[dict[str, object]] = []
    invalid: list[str] = []
    for index, value in enumerate(named_values(text, "approved_replacement"), start=1):
        normalized = (value or "").strip().strip("`")
        match = APPROVED_REPLACEMENT_RE.fullmatch(normalized)
        if not match:
            invalid.append(f"approved_replacement_record_invalid:{index}")
            continue
        chapter = int(match.group("chapter"))
        checkpoint = Path(match.group("history")).parts[2]
        history_match = re.search(r"/C(?P<number>\d{3,})\.md$", match.group("history"))
        scope = parse_chapter_range(match.group("scope"))
        if (
            history_match is None
            or int(history_match.group("number")) != chapter
            or checkpoint in {".", ".."}
            or not substantive_required(checkpoint)
            or scope is None
            or not (scope[0] <= chapter <= scope[1])
            or match.group("history_hash") != match.group("old")
            or match.group("old") == match.group("new")
            or match.group("authority").strip() not in REPLACEMENT_AUTHORITIES
            or not valid_iso_date(match.group("approved_on"))
        ):
            invalid.append(f"approved_replacement_record_invalid:{index}")
            continue
        records.append(
            {
                "raw": normalized,
                "chapter": chapter,
                "old": match.group("old"),
                "new": match.group("new"),
                "history": match.group("history"),
                "scope": scope,
                "scope_raw": match.group("scope"),
                "authority": match.group("authority").strip(),
                "approved_on": match.group("approved_on"),
            }
        )
    return records, invalid


def replacement_record_issues(
    root: Path, text: str, *, validate_current: bool = True
) -> list[str]:
    """Validate immutable history bytes and the per-chapter replacement hash chain."""
    records, issues = parse_replacement_records(text)
    rules_path = root / "data" / "00-project-rules.md"
    try:
        rules_text = read_utf8(rules_path) if rules_path.is_file() else ""
    except UnicodeDecodeError:
        rules_text = ""
    by_chapter: dict[int, list[dict[str, object]]] = defaultdict(list)
    seen_histories: set[str] = set()
    for record in records:
        number = int(record["chapter"])
        if record["authority"] == "AUTOMATIC-WITHIN-EXPLICIT-ARCHIVE-SCOPE":
            archive_match = ARCHIVE_MODE_RE.search(rules_text)
            archive_mode = archive_match.group("mode").lower() if archive_match else None
            automatic_scope = named_value(rules_text, "automatic_archive_scope")
            automatic_date = named_value(
                rules_text, "automatic_archive_authorized_on"
            )
            if archive_mode != "automatic-when-explicitly-authorized":
                issues.append(
                    f"approved_replacement_automatic_archive_mode_invalid:C{number:03d}"
                )
            if (
                automatic_scope is None
                or automatic_scope.strip().strip("`") != record["scope_raw"]
                or parse_chapter_range(automatic_scope) != record["scope"]
            ):
                issues.append(
                    f"approved_replacement_automatic_scope_mismatch:C{number:03d}"
                )
            if not valid_iso_date(automatic_date):
                issues.append(
                    f"approved_replacement_automatic_date_invalid:C{number:03d}"
                )
            elif str(record["approved_on"]) < (automatic_date or ""):
                issues.append(
                    f"approved_replacement_approval_predates_automatic_authority:C{number:03d}"
                )
        by_chapter[number].append(record)
        history = str(record["history"])
        if history in seen_histories:
            issues.append(f"approved_replacement_history_reused:{history}")
            continue
        seen_histories.add(history)
        history_path = (root / history).resolve()
        try:
            history_path.relative_to(root)
        except ValueError:
            issues.append(f"approved_replacement_history_outside_project:C{number:03d}")
            continue
        if not history_path.is_file():
            issues.append(f"approved_replacement_history_not_found:C{number:03d}")
        elif sha256(history_path) != str(record["old"]):
            issues.append(f"approved_replacement_history_hash_mismatch:C{number:03d}")
    for number, chapter_records in sorted(by_chapter.items()):
        for previous, current in zip(chapter_records, chapter_records[1:]):
            if previous["new"] != current["old"]:
                issues.append(f"approved_replacement_hash_chain_broken:C{number:03d}")
        if validate_current:
            current_path = root / "chapters" / f"C{number:03d}.md"
            if not current_path.is_file():
                issues.append(f"approved_replacement_current_chapter_missing:C{number:03d}")
            elif sha256(current_path) != str(chapter_records[-1]["new"]):
                issues.append(f"approved_replacement_current_hash_mismatch:C{number:03d}")
    return issues


def candidate_scope_issues(
    numbers: list[int],
    candidate_scope: tuple[int, int],
    recorded_waterline: int,
) -> list[str]:
    """Check that a candidate scope covers every appended chapter and any replacement range."""
    issues: list[str] = []
    last_candidate_chapter = numbers[-1] if numbers else 0
    if recorded_waterline > last_candidate_chapter:
        issues.append("candidate_waterline_beyond_candidate_image")
    elif last_candidate_chapter > recorded_waterline and not (
        candidate_scope[0] <= recorded_waterline + 1
        and candidate_scope[1] == last_candidate_chapter
    ):
        issues.append("candidate_scope_does_not_cover_complete_appended_suffix")
    elif (
        last_candidate_chapter == recorded_waterline
        and candidate_scope[1] > recorded_waterline
    ):
        issues.append("candidate_replacement_scope_beyond_waterline")
    if recorded_waterline > 0 and (not numbers or numbers[0] != 1):
        issues.append("candidate_image_missing_canonical_prefix")
    return issues


def candidate_route_authority_issues(
    root: Path,
    candidate_scope: tuple[int, int] | None = None,
) -> list[str]:
    """Keep all route authority outside the unapproved candidate image."""
    issues: list[str] = []
    live_root = root.parent.parent
    live_arc_path = live_root / "data" / "10-arc-ledger.md"
    candidate_arc_path = root / "data" / "10-arc-ledger.md"
    if not live_arc_path.is_file():
        return ["candidate_live_arc_ledger_not_found"]
    if not candidate_arc_path.is_file():
        return ["candidate_arc_ledger_not_found"]
    live_arcs = arc_sections(live_arc_path)
    candidate_arcs = arc_sections(candidate_arc_path)
    if set(candidate_arcs) != set(live_arcs):
        issues.append("candidate_arc_authority_set_mismatch_live")
    mutable_arc_numbers: set[int] = set()
    if candidate_scope is not None:
        for arc_number, section in live_arcs.items():
            planned_values = inline_values(section, ("Planned range:", "计划范围:"))
            planned_range = (
                parse_chapter_range(planned_values[0])
                if len(planned_values) == 1
                else None
            )
            if planned_range is not None and not (
                planned_range[1] < candidate_scope[0]
                or planned_range[0] > candidate_scope[1]
            ):
                mutable_arc_numbers.add(arc_number)

    mutable_fields = (
        "Actual progress:",
        "Activated-module movements or references, when applicable:",
        "Boundary audit required:",
        "Boundary audit evidence location:",
        "Boundary audit exact range and chapter hashes:",
        "Boundary audit verdict:",
        "Boundary audit canonical nine-part deep-solution signature:",
        "Boundary audit comparison with recent units:",
        "Boundary audit consequence and compensation state:",
        "Boundary audit enacted counterreading, when active:",
        "Boundary audit promise coupling under the declared topology:",
        "Boundary audit renewed reader-return evidence:",
    )

    def immutable_arc_projection(text: str) -> tuple[str, list[str]]:
        """Mask only one canonical mutable value inside each real arc section.

        Keeping the field line in place makes its position, spelling, count, and
        every byte outside parsed arc sections immutable.  In particular, a
        candidate cannot hide an authority claim in the preamble by giving it a
        mutable-field-looking prefix.
        """
        projection_issues: list[str] = []
        matches = list(ARC_HEADING_RE.finditer(text))
        if not matches:
            return text, projection_issues
        parts: list[str] = [text[: matches[0].start()]]
        authority_claim = re.compile(
            r"(?i)(?:\bauthority\s*=|\bAPPROVED\s+BY\b|"
            r"\bAUTHORI[ZS](?:E|ED|ATION)\b|作者批准|用户批准|授权)"
        )
        for index, match in enumerate(matches):
            end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
            section = text[match.start():end]
            arc_number = int(match.group("number"))
            arc_id = f"A{arc_number:03d}"
            lines = section.splitlines(keepends=True)
            if arc_number not in mutable_arc_numbers:
                parts.append(section)
                continue
            field_indexes: dict[str, list[int]] = {
                field: [
                    line_index
                    for line_index, line in enumerate(lines)
                    if line.startswith(f"- {field}")
                ]
                for field in mutable_fields
            }
            for field, indexes in field_indexes.items():
                if len(indexes) != 1:
                    # Do not mask a missing or duplicated field.  The resulting
                    # byte difference remains visible to the live comparison.
                    continue
                line_index = indexes[0]
                line = lines[line_index]
                ending = "\n" if line.endswith("\n") else ""
                value = line[len(f"- {field}") :].removesuffix("\n")
                if authority_claim.search(value):
                    projection_issues.append(
                        f"candidate_mutable_arc_field_claims_authority:{arc_id}:{field[:-1]}"
                    )
                lines[line_index] = f"- {field}<candidate-mutable-value>{ending}"
            parts.append("".join(lines))
        return "".join(parts), projection_issues

    try:
        live_arc_text = read_utf8(live_arc_path)
        candidate_arc_text = read_utf8(candidate_arc_path)
    except UnicodeDecodeError:
        issues.append("candidate_arc_authority_not_utf8")
    else:
        candidate_projection, projection_issues = immutable_arc_projection(
            candidate_arc_text
        )
        live_projection, _ = immutable_arc_projection(live_arc_text)
        issues.extend(projection_issues)
        if candidate_projection != live_projection:
            issues.append("candidate_arc_authority_file_mismatch_live")
    for arc_number in sorted(set(candidate_arcs) | set(live_arcs)):
        arc_id = f"A{arc_number:03d}"
        candidate_section = candidate_arcs.get(arc_number)
        live_section = live_arcs.get(arc_number)
        if candidate_section is None or live_section is None:
            continue
        candidate_projection, _ = immutable_arc_projection(candidate_section)
        live_projection, _ = immutable_arc_projection(live_section)
        if candidate_projection != live_projection:
            issues.append(f"candidate_arc_authority_mismatch_live:{arc_id}")

    route_pattern = re.compile(r"^A\d{3,}-route-comparison\.md$")
    live_briefs = live_root / "briefs"
    candidate_briefs = root / "briefs"
    candidate_routes = {
        path.name: path
        for path in candidate_briefs.glob("A*-route-comparison.md")
        if route_pattern.fullmatch(path.name)
    } if candidate_briefs.is_dir() else {}
    live_routes = {
        path.name: path
        for path in live_briefs.glob("A*-route-comparison.md")
        if route_pattern.fullmatch(path.name)
    } if live_briefs.is_dir() else {}
    if set(candidate_routes) != set(live_routes):
        issues.append("candidate_route_artifact_set_mismatch_live")
    for name in sorted(set(candidate_routes) & set(live_routes)):
        if candidate_routes[name].read_bytes() != live_routes[name].read_bytes():
            issues.append(f"candidate_route_artifact_mismatch_live:{name}")
    return issues


def candidate_approval_surface_sha256(live_root: Path) -> str | None:
    """Hash the complete live approval surface that must predate a candidate."""
    fixed = (
        "data/00-project-rules.md",
        "data/01-master-outline.md",
        "data/09-narrative-contract.md",
        "data/10-arc-ledger.md",
    )
    paths: list[tuple[str, Path]] = []
    for relative in fixed:
        path = live_root / relative
        if not path.is_file() or path.is_symlink():
            return None
        paths.append((relative, path))
    briefs = live_root / "briefs"
    if briefs.is_dir():
        for path in sorted(briefs.glob("A*-route-comparison.md")):
            if not re.fullmatch(r"A\d{3,}-route-comparison\.md", path.name):
                continue
            if not path.is_file() or path.is_symlink():
                return None
            paths.append((f"briefs/{path.name}", path))
    payload = "".join(
        f"{sha256(path)}  {relative}\n" for relative, path in paths
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def candidate_live_anchor_issues(
    root: Path,
    *,
    numbers: list[int],
    candidate_scope: tuple[int, int],
    candidate_waterline_text: str,
    promotion_ready: bool,
    adoption_cutoff: int | None,
) -> tuple[list[str], int | None, set[int] | None, set[int], set[int]]:
    """Bind a serial candidate image to the live project surrounding staging/."""
    issues: list[str] = []
    if root.name != "current-candidate" or root.parent.name != "staging":
        return ["candidate_scope_outside_staging_current_candidate"], None, None, set(), set()
    live_root = root.parent.parent
    issues.extend(candidate_local_staging_issues(root))
    live_waterline_path = live_root / "data" / "08-archive-waterline.md"
    live_chapters_dir = live_root / "chapters"
    if not live_waterline_path.is_file() or not live_chapters_dir.is_dir():
        return ["candidate_live_project_not_found"], None, None, set(), set()
    try:
        live_waterline_text = read_utf8(live_waterline_path)
    except UnicodeDecodeError:
        return ["candidate_live_waterline_not_utf8"], None, None, set(), set()

    # A chapter candidate may carry prose and derived state, but it may not
    # mint or enlarge its own direction, drafting, or archive powers.
    live_rules_path = live_root / "data" / "00-project-rules.md"
    candidate_rules_path = root / "data" / "00-project-rules.md"
    if not live_rules_path.is_file():
        issues.append("candidate_live_project_rules_not_found")
    elif not candidate_rules_path.is_file():
        issues.append("candidate_project_rules_not_found")
    else:
        live_rules_raw = live_rules_path.read_bytes()
        if candidate_rules_path.read_bytes() != live_rules_raw:
            issues.append("candidate_project_rules_mismatch_live")
        try:
            live_rules_text = live_rules_raw.decode("utf-8")
        except UnicodeDecodeError:
            issues.append("candidate_live_project_rules_not_utf8")
        else:
            direction_scope = parse_chapter_range(
                named_value(live_rules_text, "current_direction_scope")
            )
            if direction_scope is not None and not (
                direction_scope[0] <= candidate_scope[0]
                and direction_scope[1] >= candidate_scope[1]
            ):
                issues.append(
                    "candidate_scope_outside_live_current_direction_scope"
                )
    for filename, label in (
        ("01-master-outline.md", "master_outline"),
        ("09-narrative-contract.md", "narrative_contract"),
    ):
        live_upstream = live_root / "data" / filename
        candidate_upstream = root / "data" / filename
        if not live_upstream.is_file():
            issues.append(f"candidate_live_{label}_not_found")
        elif not candidate_upstream.is_file():
            issues.append(f"candidate_{label}_not_found")
        elif candidate_upstream.read_bytes() != live_upstream.read_bytes():
            issues.append(f"candidate_{label}_mismatch_live")
    issues.extend(candidate_route_authority_issues(root, candidate_scope))
    preliminary_live_matches = list(WATERLINE_RE.finditer(live_waterline_text))
    preliminary_live_through = (
        int(preliminary_live_matches[0].group("number"))
        if len(preliminary_live_matches) == 1
        else None
    )
    preliminary_changed_locked: set[int] = set()
    if preliminary_live_through is not None:
        for number in range(1, preliminary_live_through + 1):
            live_chapter = live_root / "chapters" / f"C{number:03d}.md"
            candidate_chapter = root / "chapters" / f"C{number:03d}.md"
            if (
                live_chapter.is_file()
                and candidate_chapter.is_file()
                and live_chapter.read_bytes() != candidate_chapter.read_bytes()
            ):
                preliminary_changed_locked.add(number)
    protected_artifact_patterns = (
        ("briefs", re.compile(r"C(?P<number>\d{3,})-execution-brief\.md")),
        (
            "reviews",
            re.compile(
                r"C(?P<number>\d{3,})-(?:continuity|narrative|line-voice|reader-pull)\.md"
            ),
        ),
    )
    for directory, pattern in protected_artifact_patterns:
        live_directory = live_root / directory
        candidate_directory = root / directory
        live_files = {
            path.name: path
            for path in live_directory.iterdir()
            if live_directory.is_dir() and path.is_file() and pattern.fullmatch(path.name)
        } if live_directory.is_dir() else {}
        candidate_files = {
            path.name: path
            for path in candidate_directory.iterdir()
            if candidate_directory.is_dir()
            and path.is_file()
            and pattern.fullmatch(path.name)
        } if candidate_directory.is_dir() else {}
        for name in sorted(set(live_files) | set(candidate_files)):
            match = pattern.fullmatch(name)
            assert match is not None
            number = int(match.group("number"))
            candidate_owned_number = (
                number in preliminary_changed_locked
                or (
                    preliminary_live_through is not None
                    and number > preliminary_live_through
                    and candidate_scope[0] <= number <= candidate_scope[1]
                )
            )
            if candidate_owned_number:
                continue
            live_path = live_files.get(name)
            candidate_path = candidate_files.get(name)
            if live_path is None or candidate_path is None:
                issues.append(
                    f"candidate_out_of_scope_artifact_set_mismatch:{directory}/{name}"
                )
            elif live_path.read_bytes() != candidate_path.read_bytes():
                issues.append(
                    f"candidate_out_of_scope_artifact_mismatch:{directory}/{name}"
                )
    anchor_path = root / "staging" / "live-base-waterline.sha256"
    if not anchor_path.is_file():
        issues.append("candidate_live_base_waterline_anchor_missing")
    elif anchor_path.is_symlink():
        issues.append("candidate_live_base_waterline_anchor_invalid")
    else:
        try:
            anchor_raw = anchor_path.read_bytes()
        except OSError:
            issues.append("candidate_live_base_waterline_anchor_unreadable")
        else:
            approval_surface_hash = candidate_approval_surface_sha256(live_root)
            expected_anchor = (
                f"{sha256(live_waterline_path)}  data/08-archive-waterline.md\n"
                f"{approval_surface_hash or '0' * 64}  approval-surface\n"
            ).encode("ascii")
            if not re.fullmatch(
                br"[0-9a-f]{64}  data/08-archive-waterline\.md\n"
                br"[0-9a-f]{64}  approval-surface\n",
                anchor_raw,
            ):
                issues.append("candidate_live_base_waterline_anchor_invalid")
            elif approval_surface_hash is None:
                issues.append("candidate_live_approval_surface_unavailable")
            elif anchor_raw != expected_anchor:
                issues.append("candidate_live_base_waterline_anchor_mismatch")
    issues.extend(
        f"candidate_live_{issue}"
        for issue in replacement_record_issues(
            live_root, live_waterline_text, validate_current=True
        )
    )
    issues.extend(
        f"candidate_{issue}"
        for issue in replacement_record_issues(
            root,
            candidate_waterline_text,
            validate_current=promotion_ready,
        )
    )

    live_matches = list(WATERLINE_RE.finditer(live_waterline_text))
    candidate_matches = list(WATERLINE_RE.finditer(candidate_waterline_text))
    if len(live_matches) != 1:
        issues.append("candidate_live_verified_through_invalid")
        return issues, None, None, set(), set()
    live_through = int(live_matches[0].group("number"))
    candidate_through = (
        int(candidate_matches[0].group("number"))
        if len(candidate_matches) == 1
        else None
    )

    live_baseline = named_value(live_waterline_text, "workflow_gate_baseline")
    candidate_baseline = named_value(
        candidate_waterline_text, "workflow_gate_baseline"
    )
    if live_baseline is None or candidate_baseline != live_baseline:
        issues.append("candidate_workflow_gate_baseline_mismatch_live")
    if named_value(
        candidate_waterline_text, "legacy_root_initial_validation"
    ) != named_value(live_waterline_text, "legacy_root_initial_validation"):
        issues.append("candidate_legacy_root_initial_validation_mismatch_live")
    if named_value(
        candidate_waterline_text, "legacy_writer_input_v1_chapters"
    ) != named_value(live_waterline_text, "legacy_writer_input_v1_chapters"):
        issues.append("candidate_legacy_writer_input_v1_chapters_mismatch_live")

    if promotion_ready:
        expected_through = numbers[-1] if numbers else 0
        if candidate_through != expected_through:
            issues.append(
                "promotion_ready_waterline_mismatch:"
                f"expected_C{expected_through:03d}"
            )
    else:
        for field in (
            "verified_through",
            "canon_approval_scope",
            "canon_approval_recorded_on",
        ):
            if named_value(candidate_waterline_text, field) != named_value(
                live_waterline_text, field
            ):
                issues.append(f"candidate_prior_{field}_mismatch_live")

    issues.extend(candidate_scope_issues(numbers, candidate_scope, live_through))
    live_chapters = chapter_files(live_root, "chapters")
    live_numbers = [number for number, _ in live_chapters]
    expected_live_numbers = list(range(1, live_through + 1))
    if live_numbers != expected_live_numbers:
        issues.append("candidate_live_canon_waterline_mismatch")
    live_manifest_path = live_root / "manifest" / "chapter-hashes.sha256"
    candidate_manifest_path = root / "manifest" / "chapter-hashes.sha256"
    if not live_manifest_path.is_file():
        issues.append("candidate_live_manifest_not_found")
        live_manifest: dict[str, str] = {}
    else:
        try:
            live_manifest, invalid_live_manifest = load_manifest(live_manifest_path)
        except UnicodeDecodeError:
            issues.append("candidate_live_manifest_not_utf8")
            live_manifest, invalid_live_manifest = {}, []
        if invalid_live_manifest:
            issues.append("candidate_live_manifest_invalid")
        expected_live_paths = [f"chapters/C{number:03d}.md" for number in live_numbers]
        if list(live_manifest) != expected_live_paths:
            issues.append("candidate_live_manifest_not_exact_sorted_list")
    if not candidate_manifest_path.is_file():
        issues.append("candidate_manifest_not_found")
        candidate_manifest = {}
    else:
        try:
            candidate_manifest, invalid_candidate_manifest = load_manifest(
                candidate_manifest_path
            )
        except UnicodeDecodeError:
            issues.append("candidate_manifest_not_utf8")
            candidate_manifest, invalid_candidate_manifest = {}, []
        if invalid_candidate_manifest:
            issues.append("candidate_manifest_invalid")
        expected_candidate_paths = [
            f"chapters/C{number:03d}.md" for number in numbers
        ]
        if list(candidate_manifest) != expected_candidate_paths:
            issues.append("candidate_manifest_not_exact_sorted_list")
        for number in numbers:
            relative = f"chapters/C{number:03d}.md"
            candidate_path = root / relative
            if (
                candidate_path.is_file()
                and candidate_manifest.get(relative) != sha256(candidate_path)
            ):
                issues.append(f"candidate_manifest_hash_mismatch:C{number:03d}")
    pending_adopted: set[int] = set()
    changed_locked: set[int] = set()
    for number in range(1, live_through + 1):
        relative = Path("chapters") / f"C{number:03d}.md"
        live_path = live_root / relative
        candidate_path = root / relative
        if not live_path.is_file():
            issues.append(f"candidate_live_canon_missing:C{number:03d}")
        elif not candidate_path.is_file():
            issues.append(f"candidate_canonical_prefix_missing:C{number:03d}")
        elif candidate_path.read_bytes() != live_path.read_bytes():
            if not (candidate_scope[0] <= number <= candidate_scope[1]):
                issues.append(f"candidate_scope_outside_canon_changed:C{number:03d}")
            else:
                changed_locked.add(number)
                history_root = root / "chapters" / "history"
                matching_old_bases = [
                    path
                    for path in history_root.glob(f"*/C{number:03d}.md")
                    if path.is_file()
                    and substantive_required(path.parent.name)
                    and path.parent.name not in {".", ".."}
                    and path.read_bytes() == live_path.read_bytes()
                ] if history_root.is_dir() else []
                if not matching_old_bases:
                    issues.append(
                        f"candidate_replacement_base_history_missing_or_stale:C{number:03d}"
                    )
                if adoption_cutoff is not None and number < adoption_cutoff:
                    pending_adopted.add(number)
        live_hash = live_manifest.get(relative.as_posix())
        if live_path.is_file() and live_hash != sha256(live_path):
            issues.append(f"candidate_live_manifest_hash_mismatch:C{number:03d}")
        if not (candidate_scope[0] <= number <= candidate_scope[1]) and (
            candidate_manifest.get(relative.as_posix()) != live_hash
        ):
            issues.append(f"candidate_scope_outside_manifest_changed:C{number:03d}")

    live_adopted = parse_adopted_chapters(
        named_value(live_waterline_text, "current_workflow_adopted_chapters")
    )
    candidate_adopted = parse_adopted_chapters(
        named_value(candidate_waterline_text, "current_workflow_adopted_chapters")
    )
    if live_adopted is None:
        issues.append("candidate_live_adopted_chapters_invalid")
    if candidate_adopted is None:
        issues.append("candidate_adopted_chapters_invalid")
    if live_adopted is not None and candidate_adopted is not None:
        expected_adopted = (
            live_adopted | pending_adopted if promotion_ready else live_adopted
        )
        if candidate_adopted != expected_adopted:
            issues.append(
                "candidate_adopted_chapters_mismatch_live_and_pending:"
                + ",".join(
                    f"C{number:03d}" for number in sorted(expected_adopted)
                )
                )

    live_replacements = [
        (value or "").strip().strip("`")
        for value in named_values(live_waterline_text, "approved_replacement")
    ]
    candidate_replacements = [
        (value or "").strip().strip("`")
        for value in named_values(candidate_waterline_text, "approved_replacement")
    ]
    if not promotion_ready:
        if candidate_replacements != live_replacements:
            issues.append("candidate_preapproval_replacement_records_changed")
    elif candidate_replacements[: len(live_replacements)] != live_replacements:
        issues.append("promotion_ready_replacement_history_prefix_mismatch")
    else:
        new_raw = candidate_replacements[len(live_replacements):]
        new_text = "\n".join(
            f"approved_replacement: {value}" for value in new_raw
        )
        new_records, invalid_new = parse_replacement_records(new_text)
        if invalid_new:
            issues.append("promotion_ready_replacement_record_invalid")
        new_numbers = [int(record["chapter"]) for record in new_records]
        if len(new_numbers) != len(set(new_numbers)) or set(new_numbers) != changed_locked:
            issues.append("promotion_ready_replacement_record_scope_mismatch")
        approval_date = named_value(
            candidate_waterline_text, "canon_approval_recorded_on"
        )
        live_root_resolved = live_root.resolve()
        for record in new_records:
            number = int(record["chapter"])
            live_path = live_root_resolved / "chapters" / f"C{number:03d}.md"
            candidate_path = root / "chapters" / f"C{number:03d}.md"
            if (
                not live_path.is_file()
                or record["old"] != sha256(live_path)
                or not candidate_path.is_file()
                or record["new"] != sha256(candidate_path)
                or record["scope"] != candidate_scope
                or record["approved_on"] != approval_date
            ):
                issues.append(
                    f"promotion_ready_replacement_record_binding_mismatch:C{number:03d}"
                )
    return (
        issues,
        live_through,
        candidate_adopted,
        pending_adopted,
        changed_locked,
    )


def gate_baseline_matches(
    *,
    current_basis: str | None,
    current_chapter: int | None,
    baseline_basis: str,
    baseline_chapter: int,
) -> bool:
    return (
        current_basis is not None
        and current_chapter is not None
        and current_basis == baseline_basis
        and current_chapter == baseline_chapter
    )


def validate_forward_gate(
    *,
    label: str,
    effective_from: int | None,
    basis: str | None,
    locked_numbers: list[int],
    draft_numbers: list[int],
) -> list[str]:
    issues: list[str] = []
    if effective_from is None or basis is None:
        return issues
    all_working_numbers = locked_numbers + draft_numbers
    next_unwritten = max(all_working_numbers) + 1 if all_working_numbers else 1
    if effective_from > next_unwritten:
        issues.append(f"{label}_effective_from_skips_chapters:C{effective_from:03d}")
    if draft_numbers and effective_from > draft_numbers[0]:
        issues.append(f"{label}_effective_from_skips_current_drafts:C{effective_from:03d}")
    if basis == "new-project" and effective_from != 1:
        issues.append(f"new_project_{label}_must_start_at_C001")
    elif basis == "forward-migration":
        locked_through = max(locked_numbers) if locked_numbers else 0
        # At initial migration the gate must be the first controlling draft or
        # next unwritten chapter. Once that chapter has entered locked history,
        # the recorded gate is permanent and must not move with the waterline.
        if effective_from > locked_through:
            expected = draft_numbers[0] if draft_numbers else locked_through + 1
            if effective_from != expected:
                issues.append(
                    f"forward_migration_{label}_start_mismatch:expected_C{expected:03d}"
                )
    return issues


def completed_unit_cold_context_numbers(
    root: Path,
    chapter_number: int | None,
    bindings: list[tuple[str, str]] | None,
) -> set[int]:
    """Permit whole-unit hindsight only when the blind sources bind its full text.

    Eligibility uses the approved unit and exact prose, not a mutable current cadence;
    accepted draft bindings therefore remain valid after byte-identical promotion.
    """
    if chapter_number is None or bindings is None:
        return set()
    arc_path = root / "data" / "10-arc-ledger.md"
    if duplicate_heading_numbers(arc_path, ARC_HEADING_RE):
        return set()
    covering: list[tuple[str, tuple[int, int]]] = []
    for section in arc_sections(arc_path).values():
        ranges = inline_values(section, ("Planned range:", "计划范围:"))
        planned = parse_chapter_range(ranges[0]) if len(ranges) == 1 else None
        if planned is not None and planned[0] <= chapter_number <= planned[1]:
            covering.append((section, planned))
    if len(covering) != 1:
        return set()
    section, (start, end) = covering[0]
    approval = inline_values(section, ("Approval state and authority:",))
    if len(approval) != 1 or approval_authority_issues(approval[0], issue_prefix="cold_unit"):
        return set()
    for number in range(start, end + 1):
        paths = [root / namespace / f"C{number:03d}.md" for namespace in ("chapters", "drafts")]
        current = [path for path in paths if path.is_file() and not path.is_symlink()]
        if len(current) != 1:
            return set()
        matches = []
        for relative, digest in bindings:
            if relative not in {f"chapters/C{number:03d}.md", f"drafts/C{number:03d}.md"}:
                continue
            source = root / relative
            if not source.is_file():
                source = historical_promoted_draft_surrogate(root, relative, digest)
            if source is not None and source.resolve() == current[0].resolve() and digest == sha256(current[0]):
                matches.append(relative)
        if len(matches) != 1:
            return set()
    return set(range(start, end + 1))


def strict_reader_pull_report_issues(
    report_path: Path,
    chapter_id: str,
    accepted_verdict: str | None,
    reviewed_text_path: Path | None = None,
    *,
    candidate_scope: tuple[int, int] | None = None,
    candidate_replacement_numbers: set[int] | None = None,
) -> list[str]:
    """Validate the canonical two-phase cold-review container and byte binding."""
    issues: list[str] = []
    raw = report_path.read_bytes()
    if b"\r" in raw:
        issues.append(f"cold_report_non_lf_endings:{chapter_id}")
    try:
        report = raw.decode("utf-8")
    except UnicodeDecodeError:
        return issues + [f"cold_report_not_utf8:{chapter_id}"]

    begin_matches = list(re.finditer(br"(?m)^BLIND_BLOCK_BEGIN\n", raw))
    end_matches = list(re.finditer(br"(?m)^BLIND_BLOCK_END(?:\n|\Z)", raw))
    if len(begin_matches) != 1 or len(end_matches) != 1:
        return issues + [f"cold_blind_marker_count_invalid:{chapter_id}"]
    begin = begin_matches[0]
    end = end_matches[0]
    if end.start() <= begin.end() or raw[end.start() - 1:end.start()] != b"\n":
        return issues + [f"cold_blind_marker_order_invalid:{chapter_id}"]

    pre_blind = raw[:begin.start()].decode("utf-8")
    pre_schema = re.fullmatch(
        rf"# {re.escape(chapter_id)} cold reader-pull review\n"
        rf"Verdict: (?P<verdict>STRONG_PULL|SUFFICIENT_PULL|WEAK_PULL|AUTHOR_DECISION_REQUIRED|RECALIBRATE)\n"
        rf"Text SHA-256: (?P<text_hash>[0-9a-f]{{64}})\n"
        rf"Writer-input snapshot SHA-256: (?P<writer_hash>[0-9a-f]{{64}})\n\n"
        rf"## Blind-pass sources\n\n"
        rf"- Exact chapter and recent controlling prose: (?P<sources>[^\r\n]+)\n"
        rf"- Withheld design and review artifacts: {re.escape(COLD_WITHHELD_SOURCES)}\n\n"
        rf"## Spontaneous response\n\n",
        pre_blind,
    )
    if pre_schema is None:
        issues.append(f"cold_pre_block_schema_invalid:{chapter_id}")
    else:
        if accepted_verdict is not None and pre_schema.group("verdict") != accepted_verdict:
            issues.append(f"cold_pre_block_verdict_mismatch:{chapter_id}")
        source_value = pre_schema.group("sources")
        bindings = parse_evidence_bindings(source_value)
        source_issues = evidence_binding_issues(
            report_path.parent.parent,
            source_value,
            issue_prefix=f"cold_{chapter_id}_prose_sources",
        )
        issues.extend(source_issues)
        issues.extend(
            candidate_history_source_issues(
                report_path.parent.parent,
                bindings,
                candidate_scope=candidate_scope,
                candidate_replacement_numbers=candidate_replacement_numbers,
                issue_prefix=f"cold_{chapter_id}_prose_sources",
            )
        )
        chapter_number = parse_chapter_id(chapter_id)
        completed_unit_numbers = completed_unit_cold_context_numbers(
            report_path.parent.parent, chapter_number, bindings
        )
        legal_paths: list[str] = []
        if bindings is not None:
            for relative, _ in bindings:
                match = re.fullmatch(
                    r"(?P<namespace>chapters|drafts)/"
                    r"(?:history/[A-Za-z0-9][A-Za-z0-9._-]*/)?"
                    r"C(?P<number>\d{3,})\.md",
                    relative,
                )
                if match is None:
                    issues.append(
                        f"cold_prose_source_namespace_invalid:{chapter_id}:{relative}"
                    )
                    continue
                number = int(match.group("number"))
                legal_paths.append(relative)
                prose_path = report_path.parent.parent / relative
                if prose_path.is_symlink():
                    issues.append(
                        f"cold_prose_source_not_regular_file:{chapter_id}:{relative}"
                    )
                if chapter_number is not None and number > chapter_number and (
                    number not in completed_unit_numbers
                    or relative not in {f"chapters/C{number:03d}.md", f"drafts/C{number:03d}.md"}
                ):
                    issues.append(
                        f"cold_prose_source_from_future:{chapter_id}:{relative}"
                    )

            if reviewed_text_path is not None:
                try:
                    expected_current = reviewed_text_path.resolve().relative_to(
                        report_path.parent.parent.resolve()
                    ).as_posix()
                except ValueError:
                    expected_current = ""
                current_matches = []
                resolved_current = reviewed_text_path.resolve()
                for relative, expected_hash in bindings:
                    surrogate = historical_promoted_draft_surrogate(
                        report_path.parent.parent,
                        relative,
                        expected_hash,
                    )
                    if relative == expected_current or (
                        surrogate is not None
                        and surrogate.resolve() == resolved_current
                    ):
                        current_matches.append(relative)
            else:
                current_matches = [
                    path
                    for path in legal_paths
                    if path in {
                        f"chapters/{chapter_id}.md",
                        f"drafts/{chapter_id}.md",
                    }
                ]
                expected_current = current_matches[0] if current_matches else ""
            direct_current_paths = {
                f"chapters/{chapter_id}.md",
                f"drafts/{chapter_id}.md",
            }
            if (
                expected_current not in direct_current_paths
                or len(current_matches) != 1
                or not legal_paths
                or legal_paths[0] not in current_matches
            ):
                issues.append(f"cold_current_chapter_binding_invalid:{chapter_id}")
            elif bindings[0][1] != pre_schema.group("text_hash"):
                issues.append(f"cold_current_chapter_header_hash_mismatch:{chapter_id}")

    block_bytes = raw[begin.end():end.start() - 1]
    try:
        block = block_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return issues + [f"cold_blind_block_not_utf8:{chapter_id}"]
    project_root = report_path.parent.parent
    candidate_location = (
        project_root.name == "current-candidate"
        and project_root.parent.name == "staging"
    )
    if candidate_location and pre_schema is not None:
        live_root = project_root.parent.parent
        try:
            relative_report = report_path.relative_to(project_root)
        except ValueError:
            relative_report = None
        live_report_path = live_root / relative_report if relative_report else None
        same_live_raw = (
            live_report_path.read_bytes()
            if live_report_path is not None
            and live_report_path.is_file()
            and not live_report_path.is_symlink()
            else None
        )
        changed_or_new_report = same_live_raw is None or same_live_raw != raw
        if changed_or_new_report:
            comparison_paths: list[Path] = []
            live_reviews = live_root / "reviews"
            if live_reviews.is_dir():
                comparison_paths.extend(
                    path
                    for path in live_reviews.glob("C*-reader-pull.md")
                    if path.is_file() and not path.is_symlink()
                )
            candidate_reviews = project_root / "reviews"
            if candidate_reviews.is_dir():
                comparison_paths.extend(
                    path
                    for path in candidate_reviews.glob("C*-reader-pull.md")
                    if path != report_path and path.is_file() and not path.is_symlink()
                )
            for comparison_path in comparison_paths:
                comparison_raw = comparison_path.read_bytes()
                comparison_begin = re.search(
                    br"(?m)^BLIND_BLOCK_BEGIN\n", comparison_raw
                )
                comparison_end = re.search(
                    br"(?m)^BLIND_BLOCK_END(?:\n|\Z)", comparison_raw
                )
                if (
                    comparison_begin is not None
                    and comparison_end is not None
                    and comparison_end.start() > comparison_begin.end()
                    and comparison_raw[
                        comparison_begin.end():comparison_end.start() - 1
                    ] == block_bytes
                ):
                    issues.append(
                        f"cold_candidate_reused_live_blind_block:{chapter_id}"
                    )
                    break
    block_lines = block.splitlines()
    if len(block_lines) != len(BLIND_BLOCK_FIELDS) or any(
        not line.startswith(f"- {field}")
        for line, field in zip(block_lines, BLIND_BLOCK_FIELDS)
    ) or block != "\n".join(block_lines):
        issues.append(f"cold_blind_block_shape_invalid:{chapter_id}")
    expected_digest = hashlib.sha256(block_bytes).hexdigest()
    pre_blind, after_begin = report.split("BLIND_BLOCK_BEGIN\n", 1)
    _, post_blind = after_begin.split("\nBLIND_BLOCK_END", 1)
    post_tail = raw[end.end():].decode("utf-8")
    post_schema = re.fullmatch(
        r"\n## Blind-pass integrity\n\n"
        r"- Blind-pass SHA-256: (?P<blind_hash>[0-9a-f]{64})\n"
        r"- Blind block preserved byte-for-byte before contract consultation: YES\n"
        r"- Blind response returned and hashed before contract consultation: YES\n\n"
        r"## Project-route check after the blind pass\n\n"
        r"- Approved return sources consulted: (?P<return_sources>[^\r\n]+)\n"
        r"- Match or mismatch: (?P<match>[^\r\n]+)\n"
        r"- Quiet, complete-cadence, episodic, aesthetic, or other authorized route when applicable: (?P<route>[^\r\n]+)\n"
        r"- Contract supplied no absent care object, desired experience, uncertainty, payoff, or upgraded task remainder: YES\n\n"
        r"## Evidence and routing\n\n"
        r"- Conclusion — exact text evidence — reader impact — minimum outcome-level correction: (?P<conclusion>[^\r\n]+)\n"
        r"- Material counterevidence: (?P<counterevidence>[^\r\n]+)\n"
        r"- Cause scale: (?P<cause>PROSE|SCENE|CHAPTER|STRUCTURAL_UNIT|PROJECT_ENGINE)\n"
        r"- Return to: (?P<return_to>NONE|WRITER|CHAPTER_ARCHITECT|STRUCTURAL_UNIT_ARCHITECT|RECALIBRATION|AUTHOR)\n",
        post_tail,
    )
    if post_schema is None:
        issues.append(f"cold_post_block_schema_invalid:{chapter_id}")
    else:
        free_value_groups = (
            "return_sources",
            "match",
            "route",
            "conclusion",
            "counterevidence",
        )
        if any(
            "<!--" in post_schema.group(group)
            or "-->" in post_schema.group(group)
            or post_schema.group(group).lstrip().startswith(">")
            for group in free_value_groups
        ):
            issues.append(f"cold_post_block_schema_invalid:{chapter_id}")
    digest_matches = list(BLIND_HASH_RE.finditer(post_blind))
    if len(digest_matches) != 1:
        issues.append(f"cold_blind_hash_count_invalid:{chapter_id}")
    elif digest_matches[0].group("hash").lower() != expected_digest:
        issues.append(f"cold_blind_hash_mismatch:{chapter_id}")

    block_values: dict[str, str | None] = {}
    for field in BLIND_BLOCK_FIELDS:
        values = inline_values(block, (field,))
        key = re.sub(r"[^a-z0-9]+", "_", field.lower()).strip("_")
        if len(values) != 1:
            issues.append(f"cold_blind_field_count_invalid:{chapter_id}:{key}")
            continue
        block_values[field] = values[0]
        if field != "Continuation belongs primarily to:" and not substantive_required(
            values[0]
        ):
            issues.append(f"cold_blind_field_empty:{chapter_id}:{key}")
        elif field == "Continuation belongs primarily to:" and is_placeholder(values[0]):
            issues.append(f"cold_blind_field_empty:{chapter_id}:{key}")

    owner_value = block_values.get("Continuation belongs primarily to:")
    owner = (owner_value or "").strip().upper()
    if owner not in CONTINUATION_OWNERS:
        issues.append(f"cold_continuation_owner_invalid:{chapter_id}")
    elif accepted_verdict in {"STRONG_PULL", "SUFFICIENT_PULL"} and owner == "UNFINISHED_PROCESS":
        issues.append(f"cold_accepted_verdict_relies_on_unfinished_process:{chapter_id}")

    attestations = (
        "Blind block preserved byte-for-byte before contract consultation:",
        "Blind response returned and hashed before contract consultation:",
        "Contract supplied no absent care object, desired experience, uncertainty, payoff, or upgraded task remainder:",
    )
    phase_two_fields = (
        "Blind-pass SHA-256:",
        attestations[0],
        attestations[1],
        "Approved return sources consulted:",
        "Match or mismatch:",
        "Quiet, complete-cadence, episodic, aesthetic, or other authorized route when applicable:",
        attestations[2],
        "Conclusion — exact text evidence — reader impact — minimum outcome-level correction:",
        "Material counterevidence:",
        "Cause scale:",
        "Return to:",
    )
    for field in phase_two_fields:
        if inline_values(pre_blind, (field,)):
            issues.append(f"cold_phase_two_field_before_blind_block:{chapter_id}")
            break
    for field in phase_two_fields:
        if inline_values(block, (field,)):
            issues.append(f"cold_phase_two_field_inside_blind_block:{chapter_id}")
            break
    for field in (
        "Exact chapter and recent controlling prose:",
        "Withheld design and review artifacts:",
    ):
        if inline_values(post_blind, (field,)):
            issues.append(f"cold_phase_one_field_after_blind_block:{chapter_id}")
            break

    required_report_fields: tuple[tuple[str, tuple[str, ...], str], ...] = (
        ("blind_sources", ("Exact chapter and recent controlling prose:",), "pre"),
        ("withheld_sources", ("Withheld design and review artifacts:",), "pre"),
        ("approved_return_sources", ("Approved return sources consulted:",), "post"),
        ("match_or_mismatch", ("Match or mismatch:",), "post"),
        (
            "authorized_route",
            ("Quiet, complete-cadence, episodic, aesthetic, or other authorized route when applicable:",),
            "post",
        ),
        (
            "conclusion_evidence",
            ("Conclusion — exact text evidence — reader impact — minimum outcome-level correction:",),
            "post",
        ),
        ("material_counterevidence", ("Material counterevidence:",), "post"),
        ("cause_scale", ("Cause scale:",), "post"),
        ("return_to", ("Return to:",), "post"),
    )
    for key, aliases, region in required_report_fields:
        values = inline_values(pre_blind if region == "pre" else post_blind, aliases)
        if len(values) != 1:
            issues.append(f"cold_report_field_count_invalid:{chapter_id}:{key}")
        elif key == "return_to" and (values[0] or "").strip().upper() not in {
            "NONE",
            "WRITER",
            "CHAPTER_ARCHITECT",
            "STRUCTURAL_UNIT_ARCHITECT",
            "RECALIBRATION",
            "AUTHOR",
        }:
            issues.append(f"cold_report_field_invalid:{chapter_id}:{key}")
        elif key == "cause_scale" and (values[0] or "").strip().upper() not in {
            "PROSE",
            "SCENE",
            "CHAPTER",
            "STRUCTURAL_UNIT",
            "PROJECT_ENGINE",
        }:
            issues.append(f"cold_report_field_invalid:{chapter_id}:{key}")
        elif key == "conclusion_evidence" and not four_part_reader_finding(
            values[0]
        ):
            issues.append(f"cold_report_field_invalid:{chapter_id}:{key}")
        elif key not in {"return_to", "cause_scale"} and not substantive_required(
            values[0]
        ):
            issues.append(f"cold_report_field_empty:{chapter_id}:{key}")

    for field in attestations:
        values = inline_values(post_blind, (field,))
        key = re.sub(r"[^a-z0-9]+", "_", field.lower()).strip("_")
        if len(values) != 1 or (values[0] or "").strip().upper() != "YES":
            issues.append(f"cold_sequence_attestation_invalid:{chapter_id}:{key}")
    ordered_positions: list[int] = []
    for field in phase_two_fields:
        pattern = re.compile(
            rf"(?im)^\s*(?:[-*]\s*)?{re.escape(field)}"
        )
        matches = list(pattern.finditer(post_blind))
        if len(matches) == 1:
            ordered_positions.append(matches[0].start())
    if len(ordered_positions) == len(phase_two_fields) and ordered_positions != sorted(
        ordered_positions
    ):
        issues.append(f"cold_post_phase_order_invalid:{chapter_id}")
    return issues


def module_rows(contract: str) -> tuple[dict[str, list[str]], list[str]]:
    rows: dict[str, list[str]] = {}
    duplicates: list[str] = []
    for raw in contract.splitlines():
        line = raw.strip()
        if not line.startswith("|") or not line.endswith("|"):
            continue
        cells = [cell.strip().strip("`") for cell in line.strip("|").split("|")]
        if len(cells) >= 5:
            canonical_name = cells[0]
            if canonical_name not in EXPECTED_MODULES:
                continue
            if canonical_name in rows:
                duplicates.append(canonical_name)
            cells[0] = canonical_name
            rows[canonical_name] = cells
    return rows, duplicates


def draft_snapshot_sha256(drafts: list[tuple[int, Path]]) -> str:
    payload = "".join(
        f"C{number:03d} {sha256(path)}\n" for number, path in sorted(drafts)
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def draft_state_rows(text: str) -> tuple[dict[int, list[str]], list[int]]:
    """Read draft rows only from the one canonical current-draft table."""
    rows: dict[int, list[str]] = {}
    duplicates: list[int] = []
    heading = re.search(r"(?m)^## Current draft index\s*$", text)
    if heading is None:
        return rows, duplicates
    next_heading = re.search(r"(?m)^##\s+", text[heading.end():])
    end = heading.end() + next_heading.start() if next_heading else len(text)
    section_lines = text[heading.end():end].splitlines()
    header_index = next(
        (
            index
            for index, line in enumerate(section_lines)
            if line.strip().startswith("| Draft |")
        ),
        None,
    )
    if header_index is None or header_index + 1 >= len(section_lines):
        return rows, duplicates
    for raw in section_lines[header_index + 2:]:
        line = raw.strip()
        if not line.startswith("|"):
            if line:
                break
            continue
        if not line.startswith("|") or not line.endswith("|"):
            continue
        cells = [cell.strip().strip("`") for cell in line.strip("|").split("|")]
        if not cells or not CHAPTER_ID_RE.fullmatch(cells[0]):
            continue
        number = int(cells[0][1:])
        if number in rows:
            duplicates.append(number)
        rows[number] = cells
    return rows, duplicates


def draft_state_table_header_issues(text: str) -> list[str]:
    """Keep the persisted draft index aligned with the six-column parser."""
    header = (
        "| Draft | Version and text hash | Writer-input snapshot SHA-256 | "
        "Working approval | Reviews tied to both hashes | Unresolved proposals |"
    )
    separator = "|---|---|---|---|---|---|"
    heading_matches = list(re.finditer(r"(?m)^## Current draft index\s*$", text))
    if len(heading_matches) != 1:
        return ["draft_state_index_heading_invalid"]
    heading = heading_matches[0]
    next_heading = re.search(r"(?m)^##\s+", text[heading.end():])
    end = heading.end() + next_heading.start() if next_heading else len(text)
    section_lines = text[heading.end():end].splitlines()
    nonempty = [line.strip() for line in section_lines if line.strip()]
    if not nonempty or nonempty[0] != header:
        return ["draft_state_table_header_invalid"]
    if len(nonempty) < 2 or nonempty[1] != separator:
        return ["draft_state_table_separator_invalid"]
    row_numbers: list[int] = []
    for stripped in nonempty[2:]:
        if not stripped.startswith("|") or not stripped.endswith("|"):
            break
        cells = [cell.strip().strip("`") for cell in stripped.strip("|").split("|")]
        if len(cells) != 6 or not cells or not CHAPTER_ID_RE.fullmatch(cells[0]):
            return ["draft_state_table_row_invalid"]
        row_numbers.append(int(cells[0][1:]))
    if row_numbers != sorted(row_numbers):
        return ["draft_state_rows_out_of_order"]
    return []


def draft_state_control_issues(
    text: str,
    *,
    expected_canon_base: int,
    drafts: list[tuple[int, Path]],
) -> list[str]:
    """Validate each provisional control field as one exact source of truth."""
    issues: list[str] = []
    aliases = {
        "authority": ("Composition-mode authority:", "创作模式授权:"),
        "canon_base": ("Canon base and canonical waterline:", "正典基线与水位:"),
        "current_range": ("Current draft range:", "Active draft range:"),
        "snapshot": (
            "Last reviewed draft snapshot SHA-256:",
            "Last reviewed draft snapshot:",
        ),
        "history": (
            "Superseded-snapshot history location:",
            "旧快照历史位置:",
        ),
    }
    values: dict[str, str | None] = {}
    for name, field_aliases in aliases.items():
        found = inline_values(text, field_aliases)
        if len(found) != 1:
            issues.append(f"draft_state_{name}_field_count_invalid")
            continue
        values[name] = found[0]

    if (values.get("authority") or "").strip().strip("`") != "provisional-manuscript":
        issues.append("draft_state_missing_provisional_authority")
    expected_base = f"C{expected_canon_base:03d}"
    if (values.get("canon_base") or "").strip().strip("`") != expected_base:
        issues.append("draft_state_canon_base_mismatch")
    normalized_history = (
        (values.get("history") or "").strip().strip("`").replace("\\", "/").rstrip("/")
    )
    if normalized_history != "drafts/history":
        issues.append("draft_state_history_location_mismatch")

    if drafts:
        draft_numbers = [number for number, _ in drafts]
        expected_range = (draft_numbers[0], draft_numbers[-1])
        if parse_chapter_range(values.get("current_range")) != expected_range:
            issues.append("draft_state_current_range_mismatch")
        expected_snapshot = draft_snapshot_sha256(drafts)
        if (values.get("snapshot") or "").strip().strip("`").lower() != expected_snapshot:
            issues.append("draft_state_snapshot_hash_mismatch")
    else:
        if not is_placeholder(values.get("current_range")):
            issues.append("draft_state_current_range_without_drafts")
        if not is_placeholder(values.get("snapshot")):
            issues.append("draft_state_snapshot_without_drafts")
    return issues


def no_unresolved_proposals(value: str | None) -> bool:
    normalized = (value or "").strip().strip("`").strip()
    return bool(
        re.fullmatch(
            r"(?i)NONE\s*(?:—|–|-)\s*no unresolved proposal remains",
            normalized,
        )
    )


def no_promotion_blockers(value: str | None) -> bool:
    normalized = (value or "").strip().strip("`").strip()
    return bool(
        re.fullmatch(
            r"(?i)NONE\s*(?:—|–|-)\s*checked the frozen range and "
            r"no promotion blocker remains",
            normalized,
        )
    )


def provisional_draft_row_issues(
    root: Path,
    *,
    number: int,
    path: Path,
    row: list[str],
    reader_pull_effective_from: int | None,
    allow_deferred_reviews: bool = False,
) -> list[str]:
    """Validate the six-column current-draft index against exact artifacts."""
    chapter_id = f"C{number:03d}"
    if len(row) != 6:
        return [f"invalid_draft_state_row:{chapter_id}"]
    issues: list[str] = []
    digest = sha256(path)
    version_hash = DRAFT_VERSION_HASH_RE.fullmatch(
        row[1].replace("`", "").strip()
    )
    if not version_hash or version_hash.group("hash").lower() != digest:
        issues.append(f"draft_hash_mismatch_in_state_row:{chapter_id}")

    recorded_writer_hash = row[2].replace("`", "").strip().lower()
    _, expected_writer_hash = execution_brief_issues(root, chapter_number=number)
    if not re.fullmatch(r"[0-9a-f]{64}", recorded_writer_hash):
        issues.append(f"draft_writer_input_hash_invalid_in_state_row:{chapter_id}")
    elif expected_writer_hash is None:
        issues.append(f"draft_writer_input_unavailable_for_state_row:{chapter_id}")
    elif (
        recorded_writer_hash != expected_writer_hash
    ):
        issues.append(f"draft_writer_input_hash_mismatch_in_state_row:{chapter_id}")

    if row[3].upper() != "WORKING_APPROVED":
        issues.append(f"draft_not_working_approved:{chapter_id}")
    review_tokens = {
        token.strip().lower().replace("_", "-")
        for token in row[4].replace("`", "").split(";")
        if token.strip()
    }
    required_review_tokens = {
        "continuity=pass",
        "narrative=pass",
        "line-and-voice=pass",
    }
    reader_pull_active = (
        reader_pull_effective_from is not None
        and number >= reader_pull_effective_from
    )
    deferred_tokens = deferred_draft_review_tokens(reader_pull_active)
    if allow_deferred_reviews and review_tokens == deferred_tokens:
        pass
    elif reader_pull_active:
        pull_tokens = review_tokens - required_review_tokens
        if not required_review_tokens.issubset(review_tokens) or pull_tokens not in (
            {"reader-pull=strong-pull"},
            {"reader-pull=sufficient-pull"},
        ):
            issues.append(f"draft_reviews_not_bound_as_accepted:{chapter_id}")
    elif review_tokens != required_review_tokens:
        issues.append(f"draft_reviews_not_bound_as_pass:{chapter_id}")
    proposals = row[5].replace("`", "").strip()
    if not no_unresolved_proposals(proposals) and not substantive_required(proposals):
        issues.append(f"draft_unresolved_proposals_missing:{chapter_id}")
    return issues


def deferred_draft_review_tokens(reader_pull_active: bool) -> set[str]:
    tokens = {
        "continuity=pass",
        "narrative=deferred",
        "line-and-voice=deferred",
    }
    if reader_pull_active:
        tokens.add("reader-pull=deferred")
    return tokens


def working_checkpoint_scope_issues(
    root: Path,
    *,
    rules_text: str,
    composition_mode: str | None,
    cadence: str | None,
    chapters: list[tuple[int, Path]],
    drafts: list[tuple[int, Path]],
    authorized_draft_range: tuple[int, int] | None,
    candidate_requested: bool = False,
    promotion_ready: bool = False,
    initialize_legacy_root: bool = False,
) -> tuple[list[str], set[int]]:
    """Limit review deferral to the draft prefix of one approved open unit."""
    issues: list[str] = []
    if composition_mode != "provisional-manuscript":
        issues.append("working_checkpoint_requires_provisional_manuscript")
    if cadence != "structural-unit":
        issues.append("working_checkpoint_requires_structural_unit_cadence")
    if candidate_requested or promotion_ready or initialize_legacy_root:
        issues.append("working_checkpoint_incompatible_validation_mode")
    state_path = root / "drafts" / "00-draft-state.md"
    if state_path.is_file():
        state = read_utf8(state_path)
        for field in (
            "Candidate freeze range and exact hashes:",
            "Boundary review required:",
        ):
            if any(not is_placeholder(value) for value in inline_values(state, (field,))):
                issues.append("working_checkpoint_forbidden_during_freeze")
                break
    if not drafts:
        issues.append("working_checkpoint_requires_current_drafts")
    if issues:
        return issues, set()

    frontier = max(number for number, _ in chapters + drafts)
    arc_path = root / "data" / "10-arc-ledger.md"
    arcs = arc_sections(arc_path)
    if duplicate_heading_numbers(arc_path, ARC_HEADING_RE):
        issues.append("working_checkpoint_arc_headings_ambiguous")
    ranges: dict[int, tuple[int, int]] = {}
    for arc_number, section in arcs.items():
        values = inline_values(section, ("Planned range:", "计划范围:"))
        planned = parse_chapter_range(values[0]) if len(values) == 1 else None
        if planned is None:
            issues.append(f"working_checkpoint_arc_range_invalid:A{arc_number:03d}")
        else:
            ranges[arc_number] = planned
    covering = [
        number for number, (start, end) in ranges.items()
        if start <= frontier <= end
    ]
    if len(covering) != 1:
        return issues + ["working_checkpoint_frontier_unit_not_unique"], set()
    arc_number = covering[0]
    start, end = ranges[arc_number]
    if frontier >= end:
        issues.append("working_checkpoint_requires_unfinished_structural_unit")
    # A later started unit cannot conceal missing chapters in an earlier unit.
    all_numbers = {number for number, _ in chapters + drafts}
    for earlier, (earlier_start, earlier_end) in ranges.items():
        if earlier == arc_number or earlier_start > frontier:
            continue
        if earlier_end >= start:
            issues.append("working_checkpoint_started_units_overlap")
        elif not set(range(earlier_start, earlier_end + 1)).issubset(all_numbers):
            issues.append("working_checkpoint_prior_unit_incomplete")
    draft_numbers = {number for number, _ in drafts}
    deferred_scope = set(range(start, frontier + 1))
    if not deferred_scope.issubset(draft_numbers):
        issues.append("working_checkpoint_open_unit_must_be_draft_prefix")
    direction_range = parse_chapter_range(named_value(rules_text, "current_direction_scope"))
    for name, authorized in (
        ("provisional", authorized_draft_range),
        ("direction", direction_range),
    ):
        if authorized is None or not (authorized[0] <= start and end <= authorized[1]):
            issues.append(f"working_checkpoint_unit_outside_{name}_scope")
    authority = inline_values(arcs[arc_number], ("Approval state and authority:",))
    if len(authority) != 1:
        issues.append("working_checkpoint_unit_approval_count_invalid")
    else:
        issues.extend(approval_authority_issues(
            authority[0], issue_prefix="working_checkpoint_unit"
        ))
        issues.extend(delegated_arc_authority_issues(
            rules_text,
            planned_range=(start, end),
            approval_value=authority[0],
            arc_id=f"A{arc_number:03d}",
        ))
    return issues, set() if issues else deferred_scope


def provisional_freeze_issues(
    root: Path,
    *,
    draft_state: str,
    freeze_kind: str | None,
    chapters: list[tuple[int, Path]],
    drafts: list[tuple[int, Path]],
    configured_freeze_range: tuple[int, int] | None = None,
) -> list[str]:
    """Validate a prepared provisional freeze and its cited scale review."""
    issues: list[str] = []
    freeze_values = inline_values(
        draft_state, ("Candidate freeze range and exact hashes:",)
    )
    boundary_review_values = inline_values(
        draft_state, ("Boundary review required:",)
    )
    if len(freeze_values) != 1:
        issues.append("draft_freeze_range_field_count_invalid")
    if len(boundary_review_values) != 1:
        issues.append("draft_boundary_review_field_count_invalid")
    freeze_value = freeze_values[0] if len(freeze_values) == 1 else None
    boundary_review_value = (
        boundary_review_values[0]
        if len(boundary_review_values) == 1
        else None
    )
    freeze_supplied = not is_placeholder(freeze_value)
    boundary_review_supplied = not is_placeholder(boundary_review_value)
    if not (freeze_supplied or boundary_review_supplied):
        return issues
    freeze_range, freeze_hashes = parse_boundary_hashes(freeze_value)
    if freeze_range is None or freeze_hashes is None:
        return issues + ["draft_freeze_range_or_hash_grammar_invalid"]
    if (
        freeze_kind == "explicit-range"
        and freeze_range != configured_freeze_range
    ):
        issues.append("draft_freeze_range_mismatch_configured_explicit_range")

    freeze_numbers = list(range(freeze_range[0], freeze_range[1] + 1))
    draft_paths = {number: path for number, path in drafts}
    current_draft_numbers = sorted(draft_paths)
    if current_draft_numbers and freeze_range[0] != current_draft_numbers[0]:
        issues.append("draft_freeze_must_start_at_first_current_draft")
    if (
        freeze_kind == "full-manuscript"
        and current_draft_numbers
        and freeze_range != (current_draft_numbers[0], current_draft_numbers[-1])
    ):
        issues.append("full_manuscript_freeze_must_cover_all_current_drafts")
    if list(freeze_hashes) != freeze_numbers:
        issues.append("draft_freeze_hash_order_or_coverage_invalid")
    else:
        for number in freeze_numbers:
            draft_path = draft_paths.get(number)
            if draft_path is None:
                issues.append(f"draft_freeze_chapter_not_current:C{number:03d}")
            elif freeze_hashes[number] != sha256(draft_path):
                issues.append(f"draft_freeze_hash_mismatch:C{number:03d}")
    rows, _ = draft_state_rows(draft_state)
    for number in freeze_numbers:
        row = rows.get(number)
        if row is None or len(row) != 6:
            issues.append(f"draft_freeze_state_row_invalid:C{number:03d}")
        elif not no_unresolved_proposals(row[5]):
            issues.append(f"draft_freeze_unresolved_proposals:C{number:03d}")
    blocker_values = inline_values(draft_state, ("Promotion blockers:",))
    if len(blocker_values) != 1:
        issues.append("draft_promotion_blockers_field_count_invalid")
    elif not no_promotion_blockers(blocker_values[0]):
        issues.append("draft_promotion_blockers_not_clear")
    if not boundary_review_supplied:
        return issues + ["draft_boundary_review_missing_for_freeze"]

    review_match = re.fullmatch(
        r"continuity=(?P<continuity>reviews/[^\r\n;|]+@[0-9a-f]{64})"
        r" \| narrative=(?P<narrative>reviews/[^\r\n;|]+@[0-9a-f]{64})",
        (boundary_review_value or "").strip().strip("`"),
    )
    if review_match is None:
        return issues + ["draft_boundary_review_binding_pair_invalid"]

    def report_metadata(
        binding_value: str, kind: str
    ) -> tuple[str, str, tuple[int, int]] | None:
        bindings = parse_evidence_bindings(binding_value)
        if bindings is None or len(bindings) != 1:
            return None
        relative, _ = bindings[0]
        path = root / relative
        if not path.is_file() or path.is_symlink():
            return None
        try:
            report = read_utf8(path)
        except UnicodeDecodeError:
            return None
        lines = report.splitlines()
        if not lines:
            return None
        title = re.fullmatch(
            rf"# (?P<identity>A\d{{3,}}|V\d{{3,}}|BOOK) {kind} audit",
            lines[0],
        )
        scales = inline_values(report, ("Scale:",))
        ranges = inline_values(report, ("Range:",))
        report_range = parse_chapter_range(ranges[0]) if len(ranges) == 1 else None
        if title is None or len(scales) != 1 or report_range is None:
            return None
        return (
            title.group("identity"),
            (scales[0] or "").strip().upper(),
            report_range,
        )

    continuity_metadata = report_metadata(
        review_match.group("continuity"), "continuity"
    )
    narrative_metadata = report_metadata(
        review_match.group("narrative"), "narrative"
    )
    if (
        continuity_metadata is not None
        and narrative_metadata is not None
        and continuity_metadata != narrative_metadata
    ):
        issues.append("draft_boundary_review_pair_scope_mismatch")

    allowed_by_kind = {
        "arc": {"STRUCTURAL_UNIT"},
        "volume": {"LONG-ARC_OR_VOLUME"},
        "full-manuscript": {"WHOLE-BOOK"},
        "explicit-range": {
            "STRUCTURAL_UNIT",
            "LONG-ARC_OR_VOLUME",
            "WHOLE-BOOK",
        },
    }
    required_identity: str | None = None
    if freeze_kind == "arc":
        exact_arcs: list[int] = []
        for arc_number, section in arc_sections(
            root / "data" / "10-arc-ledger.md"
        ).items():
            planned_values = inline_values(section, ("Planned range:", "计划范围:"))
            if (
                len(planned_values) == 1
                and parse_chapter_range(planned_values[0]) == freeze_range
            ):
                exact_arcs.append(arc_number)
        if len(exact_arcs) != 1:
            issues.append("draft_freeze_arc_range_not_unique_in_arc_ledger")
        else:
            required_identity = f"A{exact_arcs[0]:03d}"
    all_working = sorted(number for number, _ in chapters + drafts)
    scale_expected_range = (
        (all_working[0], all_working[-1])
        if freeze_kind == "full-manuscript" and all_working
        else freeze_range
    )
    validation_kwargs = {
        "arc_id": "PROVISIONAL-FREEZE",
        "expected_range": scale_expected_range,
        "working_paths": {number: path for number, path in chapters + drafts},
        "require_matching_arc_identity": False,
        "allowed_scales": allowed_by_kind.get(freeze_kind or "", set()),
        "require_exact_range": freeze_kind
        in {"arc", "volume", "explicit-range", "full-manuscript"},
        "required_identity": required_identity,
    }
    issues.extend(
        referenced_narrative_scale_report_issues(
            root,
            review_match.group("continuity"),
            report_kind="continuity",
            issue_namespace="provisional_freeze_continuity_report",
            **validation_kwargs,
        )
    )
    issues.extend(
        referenced_narrative_scale_report_issues(
            root,
            review_match.group("narrative"),
            **validation_kwargs,
        )
    )
    return issues


CORE_REVIEW_SCHEMAS: dict[str, tuple[str, tuple[tuple[str, tuple[str, ...]], ...]]] = {
    "continuity": (
        "continuity review",
        (
            ("Sources and hashes", ()),
            (
                "Opening state, time, and location",
                ("Conclusion:", "Exact evidence:", "Impact:", "Minimum correction:"),
            ),
            (
                "Identity, relationships, and physical state",
                ("Conclusion:", "Exact evidence:", "Impact:", "Minimum correction:"),
            ),
            (
                "Character knowledge",
                ("Conclusion:", "Exact evidence:", "Impact:", "Minimum correction:"),
            ),
            (
                "Quantities, money, documents, objects, and access",
                ("Conclusion:", "Exact evidence:", "Impact:", "Minimum correction:"),
            ),
            (
                "Consequences, promises, threats, and deadlines",
                ("Conclusion:", "Exact evidence:", "Impact:", "Minimum correction:"),
            ),
            (
                "Foreshadowing, approved direction, and closing state",
                ("Conclusion:", "Exact evidence:", "Impact:", "Minimum correction:"),
            ),
            (
                "Blockers, authority conflicts, and proposals",
                (),
            ),
        ),
    ),
    "narrative": (
        "narrative review",
        (
            ("Sources, constitution route, and comparison window", ()),
            (
                "Causality and scene value",
                (
                    "Conclusion:",
                    "Exact text evidence:",
                    "Impact:",
                    "Minimum correction:",
                    "KEEP / COMPRESS / MERGE / CUT:",
                ),
            ),
            (
                "Character mode, narrative weight, and ensemble topology",
                ("Conclusion:", "Exact text evidence:", "Impact:", "Minimum correction:"),
            ),
            (
                "Narrator authority, distance, and inference",
                ("Conclusion:", "Exact text evidence:", "Impact:", "Minimum correction:"),
            ),
            (
                "Social force and opposition pressure",
                ("Conclusion:", "Exact text evidence:", "Impact:", "Minimum correction:"),
            ),
            (
                "Persistent consequence and tragic causality",
                ("Conclusion:", "Exact text evidence:", "Impact:", "Minimum correction:"),
            ),
            (
                "Theme and genre promise",
                ("Conclusion:", "Exact text evidence:", "Impact:", "Minimum correction:"),
            ),
            (
                "Transformative recurrence, pacing, and ending",
                (
                    "Conclusion:",
                    "Exact text evidence and comparison:",
                    "Impact:",
                    "Minimum correction:",
                ),
            ),
        ),
    ),
    "line-voice": (
        "line-and-voice review",
        (
            ("Sources and project-specific voice route", ()),
            (
                "Dialogue interchangeability",
                ("Conclusion — evidence — impact — minimum correction:",),
            ),
            (
                "Explanation and inference",
                (
                    "Triple-explanation test:",
                    "Abstract-commentary authorization:",
                    "Conclusion — evidence — impact — minimum correction:",
                ),
            ),
            (
                "Language source and rhythm",
                (
                    "Generic-language test:",
                    "Figurative, social, period, and narrator source:",
                    "Mechanical-pattern test:",
                    "Conclusion — evidence — impact — minimum correction:",
                ),
            ),
            (
                "Narrator authority and ending residue",
                ("Conclusion — evidence — impact — minimum correction:",),
            ),
            (
                "Intentional marked devices",
                (
                    "Authorized commentary, abstraction, refrain, repetition, stylization, or None:",
                    "Why it passes or fails in this context:",
                ),
            ),
        ),
    ),
}


def substantive_review_field(value: str | None) -> bool:
    """Allow an evidence-backed checked-none, but never a bare placeholder."""
    if substantive_or_inactive(value):
        normalized = re.sub(
            r"\s+", " ", (value or "").strip().strip("`").strip()
        )
        return len(normalized) >= 3 and normalized.upper() not in {
            "PASS",
            "PASSED",
            "OK",
            "CLEAR",
            "VALID",
            "CHECKED",
        } and not re.match(
            r"(?i)^(?:AUTHOR_DECISION_REQUIRED|RECALIBRATE|REVISE|BLOCKED|"
            r"PENDING|PROPOSED|TBD|UNKNOWN)(?:$|\s*(?:—|–|-|:))",
            normalized,
        )
    normalized = (value or "").strip().strip("`").strip()
    return bool(
        not re.search(
            r"\b(?:AUTHOR_DECISION_REQUIRED|RECALIBRATE|REVISE|BLOCKED|"
            r"PENDING|PROPOSED|TBD|UNKNOWN)\b",
            normalized,
            re.IGNORECASE,
        )
        and
        re.fullmatch(
            r"(?is)None\s*(?:—|–|-)\s*(?:checked|after checking|no issue after checking)\s+\S.{5,}",
            normalized,
        )
    )


def pass_compatible_review_field(value: str | None) -> bool:
    """Reject an unresolved state in a field that supports a PASS verdict."""
    if not substantive_review_field(value):
        return False
    normalized = re.sub(r"\s+", " ", (value or "").strip().strip("`"))
    return not re.search(
        r"(?i)(?:"
        r"^(?:AUTHOR_DECISION_REQUIRED|RECALIBRATE|REVISE|BLOCKED|"
        r"PENDING|PROPOSED|TBD|UNKNOWN)\b|"
        r"\bneeds?\s+(?:RECALIBRATE|REVISE|AUTHOR_DECISION_REQUIRED)\b|"
        r"\b(?:remains?|still)\s+(?:pending|unresolved|blocked|unknown)\b|"
        r"\b(?:approval|source|authority|decision|issue|finding)\s+"
        r"(?:is|remains)\s+(?:still\s+)?(?:missing|pending|unresolved|"
        r"blocked|unknown|required)\b|"
        r"\bauthor\s+must\s+(?:choose|decide|approve)\b|"
        r"(?:仍|尚)(?:待定|未决|受阻|未知)|需(?:作者|用户)(?:选择|决定|批准)"
        r")",
        normalized,
    )


def checked_none_correction(value: str | None) -> bool:
    """Require an explicit checked-none correction for a PASS judgment."""
    normalized = re.sub(r"\s+", " ", (value or "").strip().strip("`"))
    return bool(
        pass_compatible_review_field(normalized)
        and re.fullmatch(
            r"(?i)None\s*(?:—|–|-)\s*(?:checked|after checking) "
            r".{3,} and no correction is required",
            normalized,
        )
    )


def four_part_review_finding(value: str | None) -> bool:
    """Require conclusion, evidence, impact, and correction as four real parts."""
    if value is None:
        return False
    parts = re.split(r"\s+(?:—|–)\s+", value.strip().strip("`"))
    return (
        len(parts) == 4
        and pass_compatible_review_field(parts[0])
        and substantive_review_field(parts[1])
        and pass_compatible_review_field(parts[2])
        and checked_none_correction(parts[3])
    )


def four_part_reader_finding(value: str | None) -> bool:
    """Require four real cold-reader parts while allowing a bounded correction."""
    if value is None:
        return False
    parts = re.split(r"\s+(?:—|–)\s+", value.strip().strip("`"))
    return (
        len(parts) == 4
        and pass_compatible_review_field(parts[0])
        and substantive_review_field(parts[1])
        and pass_compatible_review_field(parts[2])
        and substantive_review_field(parts[3])
    )


def chapter_review_structure_issues(
    root: Path,
    report: str,
    *,
    kind: str,
    chapter_id: str,
    text_path: Path,
) -> list[str]:
    """Validate the canonical evidence container, not literary judgment."""
    schema = CORE_REVIEW_SCHEMAS.get(kind)
    if schema is None:
        return []
    title_suffix, sections = schema
    issues: list[str] = []
    first_line = report.splitlines()[0] if report.splitlines() else ""
    if first_line != f"# {chapter_id} {title_suffix}":
        issues.append(f"review_title_invalid:{chapter_id}:{kind}")

    expected_headings = [f"## {heading}" for heading, _ in sections]
    first_heading_position = report.find(expected_headings[0])
    header_verdicts = {
        "continuity": "PASS|REVISE|BLOCKED|AUTHOR_DECISION_REQUIRED",
        "narrative": "PASS|REVISE|AUTHOR_DECISION_REQUIRED|RECALIBRATE",
        "line-voice": "PASS|REVISE|AUTHOR_DECISION_REQUIRED|RECALIBRATE",
    }
    expected_header = re.compile(
        rf"# {re.escape(chapter_id)} {re.escape(title_suffix)}\n"
        rf"Verdict: (?:{header_verdicts[kind]})\n"
        rf"Text SHA-256: [0-9a-f]{{64}}\n"
        rf"(?:Writer-input snapshot SHA-256: [0-9a-f]{{64}}\n)?\n"
    )
    if (
        first_heading_position < 0
        or expected_header.fullmatch(report[:first_heading_position]) is None
    ):
        issues.append(f"review_header_schema_invalid:{chapter_id}:{kind}")
    actual_headings = re.findall(r"(?m)^##\s+[^\r\n]+\s*$", report)
    if actual_headings != expected_headings:
        issues.append(f"review_heading_schema_invalid:{chapter_id}:{kind}")
        return issues

    heading_matches = [
        re.search(rf"(?m)^{re.escape(heading)}\s*$", report)
        for heading in expected_headings
    ]
    if any(match is None for match in heading_matches):
        issues.append(f"review_heading_schema_invalid:{chapter_id}:{kind}")
        return issues

    for index, ((heading, required_fields), match) in enumerate(
        zip(sections, heading_matches)
    ):
        assert match is not None
        end = (
            heading_matches[index + 1].start()
            if index + 1 < len(heading_matches)
            and heading_matches[index + 1] is not None
            else len(report)
        )
        body = report[match.end():end].strip()
        if not substantive_required(body):
            issues.append(
                f"review_section_empty:{chapter_id}:{kind}:"
                + re.sub(r"[^a-z0-9]+", "_", heading.lower()).strip("_")
            )
            continue
        if heading.startswith("Sources"):
            source_values = inline_values(body, ("Source bindings:",))
            if len(source_values) != 1:
                issues.append(f"review_sources_invalid:{chapter_id}:{kind}")
                continue
            issues.extend(
                evidence_binding_issues(
                    root,
                    source_values[0],
                    issue_prefix=f"review_sources:{chapter_id}:{kind}",
                )
            )
            bindings = parse_evidence_bindings(source_values[0])
            try:
                current_relative = text_path.resolve().relative_to(
                    root.resolve()
                ).as_posix()
            except ValueError:
                current_relative = ""
            current_binding_count = 0
            if bindings is not None:
                resolved_current = text_path.resolve()
                for relative, expected_hash in bindings:
                    surrogate = historical_promoted_draft_surrogate(
                        root, relative, expected_hash
                    )
                    if relative == current_relative or (
                        surrogate is not None
                        and surrogate.resolve() == resolved_current
                    ):
                        current_binding_count += 1
            if bindings is None or current_binding_count != 1:
                issues.append(
                    f"review_sources_missing_current_text:{chapter_id}:{kind}"
                )
            continue
        if heading == "Blockers, authority conflicts, and proposals":
            lines = [line.strip() for line in body.splitlines() if line.strip()]
            checked_none = bool(
                len(lines) == 1
                and re.fullmatch(
                    r"- None\s*(?:—|–|-)\s*checked [^\r\n]{4,} and no "
                    r"(?:authority conflict or )?blocker remains",
                    lines[0],
                    re.IGNORECASE,
                )
            )
            findings = inline_values(
                body,
                ("Conclusion — exact evidence — impact — minimum correction:",),
            )
            valid_finding = len(lines) == 1 and len(findings) == 1 and four_part_review_finding(
                findings[0]
            )
            if not (checked_none or valid_finding):
                issues.append(
                    f"review_blockers_section_invalid:{chapter_id}:{kind}"
                )
            continue
        for field in required_fields:
            values = inline_values(body, (field,))
            if len(values) != 1:
                issues.append(
                    f"review_field_count_invalid:{chapter_id}:{kind}:"
                    + re.sub(r"[^a-z0-9]+", "_", field.lower()).strip("_")
                )
            else:
                if field.startswith("Conclusion — evidence — impact"):
                    if not four_part_review_finding(values[0]):
                        issues.append(
                            f"review_four_part_finding_invalid:{chapter_id}:{kind}:"
                            + re.sub(r"[^a-z0-9]+", "_", field.lower()).strip("_")
                        )
                    continue
                if field == "KEEP / COMPRESS / MERGE / CUT:":
                    if (values[0] or "").strip().upper() not in {
                        "KEEP",
                        "COMPRESS",
                        "MERGE",
                        "CUT",
                    }:
                        issues.append(
                            f"review_scene_disposition_invalid:{chapter_id}:{kind}"
                        )
                    continue
                if not substantive_review_field(values[0]):
                    issues.append(
                        f"review_field_empty:{chapter_id}:{kind}:"
                        + re.sub(r"[^a-z0-9]+", "_", field.lower()).strip("_")
                    )
                elif field == "Minimum correction:" and not checked_none_correction(
                    values[0]
                ):
                    issues.append(
                        f"review_field_not_pass_compatible:{chapter_id}:{kind}:"
                        + re.sub(r"[^a-z0-9]+", "_", field.lower()).strip("_")
                    )
                elif field in {"Conclusion:", "Impact:"} and not pass_compatible_review_field(
                    values[0]
                ):
                    issues.append(
                        f"review_field_not_pass_compatible:{chapter_id}:{kind}:"
                        + re.sub(r"[^a-z0-9]+", "_", field.lower()).strip("_")
                    )
    return issues


def review_report_issues(
    root: Path,
    files: list[tuple[int, Path]],
    core_review_effective_from: int | None,
    reader_pull_effective_from: int | None,
    strict_reader_pull_from: int | None,
    workflow_adopted_numbers: set[int] | None = None,
    writer_input_digests: dict[int, str | None] | None = None,
    candidate_scope: tuple[int, int] | None = None,
    candidate_replacement_numbers: set[int] | None = None,
    deferred_review_numbers: set[int] | None = None,
) -> list[str]:
    issues: list[str] = []
    reviews_dir = root / "reviews"
    if reviews_dir.is_dir():
        parallel_pattern = re.compile(
            r"^(C\d{3,})-(continuity|narrative|line-voice|reader-pull)(.+)\.md$",
            re.IGNORECASE,
        )
        for path in sorted(reviews_dir.glob("C*.md")):
            match = parallel_pattern.fullmatch(path.name)
            if match is not None:
                issues.append(
                    "parallel_current_review:"
                    f"{match.group(1).upper()}:{match.group(2).lower()}:{path.name}"
                )
    adopted_numbers = workflow_adopted_numbers or set()
    expected_writer_inputs = writer_input_digests or {}
    requested_deferred = deferred_review_numbers or set()
    deferred_numbers = {
        number for number, path in files
        if number in requested_deferred
        and path == root / "drafts" / f"C{number:03d}.md"
    }
    issues.extend(
        f"deferred_review_requires_current_draft:C{number:03d}"
        for number in sorted(requested_deferred - deferred_numbers)
    )
    for number, text_path in files:
        digest = sha256(text_path)
        required_reviews: list[tuple[str, set[str]]] = []
        if (
            (
                core_review_effective_from is not None
                and number >= core_review_effective_from
            )
            or number in adopted_numbers
            or number in deferred_numbers
        ):
            required_reviews.extend(
                [
                    ("continuity", {"PASS"}),
                    ("narrative", {"PASS"}),
                    ("line-voice", {"PASS"}),
                ]
            )
        if (
            reader_pull_effective_from is not None
            and number >= reader_pull_effective_from
        ) or number in adopted_numbers:
            required_reviews.append(
                ("reader-pull", {"STRONG_PULL", "SUFFICIENT_PULL"})
            )
        for kind, allowed_verdicts in required_reviews:
            report_path = root / "reviews" / f"C{number:03d}-{kind}.md"
            if number in deferred_numbers and kind != "continuity":
                if not report_path.exists():
                    continue
                # A deferred review is absent, never an ignored stale or failed report.
                issues.append(f"deferred_review_report_present:C{number:03d}:{kind}")
            if not report_path.is_file():
                issues.append(f"missing_review:C{number:03d}:{kind}")
                continue
            try:
                report = report_path.read_bytes().decode("utf-8")
            except UnicodeDecodeError:
                issues.append(f"review_not_utf8:C{number:03d}:{kind}")
                continue
            verdicts = [match.group("verdict").upper() for match in VERDICT_RE.finditer(report)]
            if len(verdicts) != 1:
                issues.append(f"review_verdict_count_invalid:C{number:03d}:{kind}")
            elif verdicts[0] not in allowed_verdicts:
                issues.append(
                    f"review_not_accepted:C{number:03d}:{kind}:{verdicts[0]}"
                )
            hash_matches = list(TEXT_HASH_RE.finditer(report))
            if len(hash_matches) != 1:
                issues.append(f"review_text_hash_count_invalid:C{number:03d}:{kind}")
            elif hash_matches[0].group("hash").lower() != digest:
                issues.append(f"review_text_hash_mismatch:C{number:03d}:{kind}")
            if number in expected_writer_inputs:
                writer_hashes = list(WRITER_INPUT_HASH_RE.finditer(report))
                if len(writer_hashes) != 1:
                    issues.append(
                        f"review_writer_input_hash_count_invalid:C{number:03d}:{kind}"
                    )
                elif (
                    expected_writer_inputs[number] is not None
                    and writer_hashes[0].group("hash").lower()
                    != expected_writer_inputs[number]
                ):
                    issues.append(
                        f"review_writer_input_hash_mismatch:C{number:03d}:{kind}"
                    )
            if (
                kind == "reader-pull"
                and (
                    number in adopted_numbers
                    or (
                        strict_reader_pull_from is not None
                        and number >= strict_reader_pull_from
                    )
                )
            ):
                accepted = verdicts[0] if len(verdicts) == 1 else None
                issues.extend(
                    strict_reader_pull_report_issues(
                        report_path,
                        f"C{number:03d}",
                        accepted,
                        text_path,
                        candidate_scope=candidate_scope,
                        candidate_replacement_numbers=(
                            candidate_replacement_numbers
                        ),
                    )
                )
            elif kind in CORE_REVIEW_SCHEMAS:
                issues.extend(
                    chapter_review_structure_issues(
                        root,
                        report,
                        kind=kind,
                        chapter_id=f"C{number:03d}",
                        text_path=text_path,
                    )
                )
    return issues


def exact_repeated_paragraphs(chapters: list[tuple[int, Path]]) -> list[dict]:
    seen: dict[str, list[tuple[int, str]]] = defaultdict(list)
    for number, path in chapters:
        text = read_utf8(path)
        for paragraph in re.split(r"\n\s*\n", text):
            normalized = re.sub(r"\s+", " ", paragraph.strip())
            if normalized.startswith("#") or len(normalized) < 80:
                continue
            digest = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
            seen[digest].append((number, normalized))

    repeats = []
    for digest, occurrences in seen.items():
        chapter_numbers = sorted({number for number, _ in occurrences})
        if len(chapter_numbers) < 2:
            continue
        repeats.append({
            "sha256": digest,
            "chapters": [f"C{number:03d}" for number in chapter_numbers],
            "preview": occurrences[0][1][:160],
        })
    return sorted(repeats, key=lambda item: item["chapters"])[:20]


def emit_json_report(report: dict, output_path: Path | None = None) -> None:
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if output_path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("project", type=Path)
    parser.add_argument("--output-json", type=Path)
    parser.add_argument(
        "--working-checkpoint",
        action="store_true",
        help=(
            "Check an unfinished approved provisional structural unit while "
            "explicitly deferring its draft narrative, voice, and reader reviews; "
            "success does not authorize freezing or archive promotion"
        ),
    )
    parser.add_argument(
        "--candidate-scope",
        help=(
            "Validate a preapproval serial-canon image at "
            "staging/current-candidate/ without advancing its canonical waterline"
        ),
    )
    parser.add_argument(
        "--promotion-ready",
        action="store_true",
        help=(
            "Validate an approved candidate image whose waterline and approval "
            "fields have advanced, while retaining live scope anchoring"
        ),
    )
    parser.add_argument(
        "--transaction-recovery-id",
        help=(
            "Permit validation of the live root only while recovering the one "
            "matching PREPARED or COMMITTING lock/journal transaction"
        ),
    )
    parser.add_argument(
        "--initialize-legacy-root",
        action="store_true",
        help=(
            "Run the one migration-root bootstrap validation before recording "
            "legacy_root_initial_validation"
        ),
    )
    args = parser.parse_args()

    root = args.project.resolve()
    blockers: list[str] = []
    warnings: list[str] = []
    candidate_scope = (
        parse_chapter_range(args.candidate_scope)
        if args.candidate_scope is not None
        else None
    )
    if args.candidate_scope is not None and candidate_scope is None:
        blockers.append("candidate_scope_invalid")
    if args.promotion_ready and candidate_scope is None:
        blockers.append("promotion_ready_requires_candidate_scope")
    if args.initialize_legacy_root and (
        candidate_scope is not None
        or args.promotion_ready
        or args.transaction_recovery_id is not None
        or (root.name == "current-candidate" and root.parent.name == "staging")
    ):
        blockers.append("legacy_root_initialization_requires_live_root")
    if candidate_scope is not None and not (
        root.name == "current-candidate" and root.parent.name == "staging"
    ):
        blockers.append("candidate_scope_outside_staging_current_candidate")

    missing_dirs = [name for name in REQUIRED_DIRS if not (root / name).is_dir()]
    missing_data = [name for name in REQUIRED_DATA_FILES if not (root / "data" / name).is_file()]
    blockers.extend(f"missing_directory:{name}" for name in missing_dirs)
    blockers.extend(f"missing_data_file:{name}" for name in missing_data)

    safety_blockers = required_path_containment_issues(root)
    safety_blockers.extend(authoritative_symlink_issues(root))
    safety_blockers.extend(project_text_preflight_issues(root))
    candidate_location = (
        root.name == "current-candidate" and root.parent.name == "staging"
    )
    if candidate_location and candidate_scope is None:
        safety_blockers.append("reserved_candidate_requires_candidate_scope")
    if candidate_scope is not None and candidate_location:
        live_root = root.parent.parent
        safety_blockers.extend(required_path_containment_issues(live_root))
        safety_blockers.extend(authoritative_symlink_issues(live_root))
        safety_blockers.extend(project_text_preflight_issues(live_root))
        safety_blockers.extend(candidate_local_staging_issues(root))
    if candidate_scope is not None and args.transaction_recovery_id is not None:
        safety_blockers.append("candidate_transaction_recovery_forbidden")
    transaction_root = (
        root.parent.parent
        if candidate_scope is not None
        and candidate_location
        else root
    )
    safety_blockers.extend(
        transaction_state_issues(
            transaction_root,
            recovery_id=args.transaction_recovery_id,
        )
    )
    if safety_blockers:
        blockers.extend(safety_blockers)
        emit_json_report(
            {
                "project": str(root),
                "validation_mode": "working-checkpoint" if args.working_checkpoint else "full",
                "deferred_review_chapters": [],
                "status": "blocked",
                "blockers": blockers,
                "warnings": warnings,
            },
            args.output_json,
        )
        return 1

    rules_path = root / "data" / "00-project-rules.md"
    composition_mode: str | None = None
    working_review_cadence: str | None = "chapter"
    direction_mode: str | None = None
    archive_mode: str | None = None
    source_mode: str | None = None
    authorized_draft_range: tuple[int, int] | None = None
    freeze_kind: str | None = None
    configured_freeze_range: tuple[int, int] | None = None
    reader_pull_effective_from: int | None = None
    reader_pull_review_basis: str | None = None
    narrative_execution_gate_effective_from: int | None = None
    narrative_execution_gate_basis: str | None = None
    rules_text = ""
    continuity_audit_interval = 10
    if rules_path.is_file():
        rules_text = read_utf8(rules_path)
        for field in RULE_SINGLETON_FIELDS:
            if len(named_values(rules_text, field)) > 1:
                blockers.append(f"duplicate_project_rule_field:{field}")
        cadence_values = named_values(rules_text, "working_review_cadence")
        if cadence_values:
            working_review_cadence = (cadence_values[0] or "").strip()
            if working_review_cadence not in {"chapter", "structural-unit"}:
                blockers.append("invalid_working_review_cadence")
        source_match = SOURCE_MODE_RE.search(rules_text)
        if not source_match:
            blockers.append("missing_source_mode")
        else:
            source_mode = source_match.group("mode").lower()
            if source_mode not in VALID_SOURCE_MODES:
                blockers.append(f"invalid_source_mode:{source_mode}")

        mode_match = COMPOSITION_MODE_RE.search(rules_text)
        if not mode_match:
            blockers.append("missing_composition_mode")
        else:
            composition_mode = mode_match.group("mode").lower()
            if composition_mode not in VALID_COMPOSITION_MODES:
                blockers.append(f"invalid_composition_mode:{composition_mode}")
        if working_review_cadence == "structural-unit" and composition_mode != "provisional-manuscript":
            blockers.append("structural_unit_review_cadence_requires_provisional_manuscript")

        direction_match = DIRECTION_MODE_RE.search(rules_text)
        if not direction_match:
            blockers.append("missing_direction_mode")
        else:
            direction_mode = direction_match.group("mode").lower()
            if direction_mode not in VALID_DIRECTION_MODES:
                blockers.append(f"invalid_direction_mode:{direction_mode}")
            elif direction_mode == "delegated-within-outline":
                if is_placeholder(named_value(rules_text, "direction_delegation_scope")):
                    blockers.append("missing_direction_delegation_scope")
                if not valid_iso_date(named_value(rules_text, "direction_delegation_date")):
                    blockers.append("missing_or_invalid_direction_delegation_date")

        if is_placeholder(named_value(rules_text, "current_direction_scope")):
            blockers.append("missing_current_direction_scope")
        if not valid_iso_date(named_value(rules_text, "current_direction_approved_on")):
            blockers.append("missing_or_invalid_current_direction_approved_on")

        reader_pull_effective_from = parse_chapter_id(
            named_value(rules_text, "reader_pull_review_effective_from")
        )
        if reader_pull_effective_from is None:
            blockers.append("missing_or_invalid_reader_pull_review_effective_from")

        reader_pull_review_basis = named_value(rules_text, "reader_pull_review_basis")
        if reader_pull_review_basis is None:
            blockers.append("missing_reader_pull_review_basis")
        else:
            reader_pull_review_basis = reader_pull_review_basis.strip().lower()
            if reader_pull_review_basis not in VALID_READER_PULL_BASES:
                blockers.append(
                    f"invalid_reader_pull_review_basis:{reader_pull_review_basis}"
                )
            elif reader_pull_review_basis == "author-approved-retrospective":
                if not valid_iso_date(
                    named_value(rules_text, "reader_pull_retrospective_approved_on")
                ):
                    blockers.append(
                        "missing_or_invalid_reader_pull_retrospective_approved_on"
                    )
            elif named_value(
                rules_text, "reader_pull_retrospective_approved_on"
            ) is not None:
                blockers.append("reader_pull_retrospective_date_without_basis")

        narrative_execution_gate_effective_from = parse_chapter_id(
            named_value(rules_text, "narrative_execution_gate_effective_from")
        )
        if narrative_execution_gate_effective_from is None:
            blockers.append("missing_or_invalid_narrative_execution_gate_effective_from")

        narrative_execution_gate_basis = named_value(
            rules_text, "narrative_execution_gate_basis"
        )
        if narrative_execution_gate_basis is None:
            blockers.append("missing_narrative_execution_gate_basis")
        else:
            narrative_execution_gate_basis = (
                narrative_execution_gate_basis.strip().lower()
            )
            if (
                narrative_execution_gate_basis
                not in VALID_NARRATIVE_EXECUTION_GATE_BASES
            ):
                blockers.append(
                    "invalid_narrative_execution_gate_basis:"
                    f"{narrative_execution_gate_basis}"
                )
            elif (
                narrative_execution_gate_basis
                == "author-approved-retrospective"
            ):
                if not valid_iso_date(
                    named_value(
                        rules_text,
                        "narrative_execution_retrospective_approved_on",
                    )
                ):
                    blockers.append(
                        "missing_or_invalid_narrative_execution_retrospective_approved_on"
                    )
            elif named_value(
                rules_text, "narrative_execution_retrospective_approved_on"
            ) is not None:
                blockers.append(
                    "narrative_execution_retrospective_date_without_basis"
                )

        archive_match = ARCHIVE_MODE_RE.search(rules_text)
        if not archive_match:
            blockers.append("missing_archive_mode")
        else:
            archive_mode = archive_match.group("mode").lower()
            if archive_mode not in VALID_ARCHIVE_MODES:
                blockers.append(f"invalid_archive_mode:{archive_mode}")
            elif archive_mode == "automatic-when-explicitly-authorized":
                if is_placeholder(named_value(rules_text, "automatic_archive_scope")):
                    blockers.append("missing_automatic_archive_scope")
                if not valid_iso_date(named_value(rules_text, "automatic_archive_authorized_on")):
                    blockers.append("missing_or_invalid_automatic_archive_authorized_on")
        if composition_mode == "provisional-manuscript":
            authorized_draft_range = parse_chapter_range(
                named_value(rules_text, "authorized_draft_range")
            )
            if authorized_draft_range is None:
                blockers.append("missing_or_invalid_authorized_draft_range")
            if not valid_iso_date(named_value(rules_text, "provisional_authorized_on")):
                blockers.append("missing_or_invalid_provisional_authorized_on")
            freeze_match = FREEZE_SCOPE_RE.search(rules_text)
            if not freeze_match:
                blockers.append("missing_freeze_scope")
            else:
                freeze_value = freeze_match.group("scope").strip()
                freeze_kind = freeze_value.lower().split()[0]
                if freeze_kind not in VALID_FREEZE_SCOPES:
                    blockers.append(f"invalid_freeze_scope:{freeze_kind}")
                elif freeze_kind == "explicit-range":
                    configured_freeze_range = parse_chapter_range(
                        freeze_value[len("explicit-range"):].strip()
                    )
                    if configured_freeze_range is None:
                        blockers.append("explicit_freeze_scope_missing_range")
                    elif (
                        authorized_draft_range
                        and configured_freeze_range != authorized_draft_range
                    ):
                        blockers.append("freeze_scope_does_not_match_authorized_draft_range")
            working_match = WORKING_APPROVAL_RE.search(rules_text)
            if not working_match or is_placeholder(working_match.group("meaning")):
                blockers.append("missing_working_approval_meaning")

        interval_value = named_value(rules_text, "continuity_audit_interval")
        if interval_value is not None:
            try:
                parsed_interval = int(interval_value)
            except ValueError:
                blockers.append("invalid_continuity_audit_interval")
            else:
                if parsed_interval < 1:
                    blockers.append("invalid_continuity_audit_interval")
                else:
                    continuity_audit_interval = parsed_interval

    normalized_source_hash: str | None = None
    source_audit_status: str | None = None
    source_dir = root / "source"
    if source_mode == "imported-manuscript" and source_dir.is_dir():
        originals = [
            path
            for path in source_dir.glob("original-manuscript.*")
            if path.is_file() and path.suffix.lower() in {".docx", ".md", ".txt"}
        ]
        if len(originals) != 1:
            blockers.append(f"expected_one_imported_source:found_{len(originals)}")
        allowed_imported_names = {
            "normalized-manuscript.md",
            "source-audit.json",
            *(path.name for path in originals),
        }
        blockers.extend(
            f"unexpected_imported_source_artifact:{path.name}"
            for path in sorted(source_dir.iterdir())
            if path.name not in allowed_imported_names
        )
        normalized_path = source_dir / "normalized-manuscript.md"
        audit_path = source_dir / "source-audit.json"
        if not normalized_path.is_file():
            blockers.append("missing_normalized_manuscript")
        else:
            normalized_source_hash = sha256(normalized_path)
        if not audit_path.is_file():
            blockers.append("missing_source_audit")
        else:
            try:
                audit = json.loads(read_utf8(audit_path))
            except (json.JSONDecodeError, UnicodeDecodeError):
                blockers.append("invalid_source_audit_json")
            else:
                if not isinstance(audit, dict):
                    blockers.append("invalid_source_audit_shape")
                    audit = {}
                source_audit_status = str(audit.get("status", "")).lower()
                if source_audit_status not in {"pass", "normalized_with_exact_duplicates"}:
                    blockers.append(f"source_audit_not_pass:{source_audit_status or 'missing'}")
                if audit.get("blockers") not in (None, []):
                    blockers.append("source_audit_contains_blockers")
                if len(originals) == 1 and audit.get("source_original_sha256") != sha256(originals[0]):
                    blockers.append("source_audit_original_hash_mismatch")
                if normalized_source_hash and audit.get("normalized_sha256") != normalized_source_hash:
                    blockers.append("source_audit_normalized_hash_mismatch")
    elif source_mode == "born-digital" and source_dir.is_dir():
        forbidden_imported_artifacts = sorted(
            path.name
            for path in source_dir.iterdir()
            if path.name != "provenance.md"
        )
        blockers.extend(
            f"born_digital_forbids_imported_artifact:{name}"
            for name in forbidden_imported_artifacts
        )
        provenance_path = source_dir / "provenance.md"
        if not provenance_path.is_file():
            blockers.append("missing_born_digital_provenance")
        else:
            provenance = read_utf8(provenance_path)
            provenance_briefs = inline_values(
                provenance, ("Originating brief:", "创作来源简述:")
            )
            provenance_dates = inline_values(
                provenance, ("Recorded on:", "记录日期:")
            )
            provenance_authorities = inline_values(
                provenance, ("Authority:", "授权依据:")
            )
            if len(provenance_briefs) != 1:
                blockers.append("born_digital_provenance_brief_count_invalid")
            elif is_placeholder(provenance_briefs[0]):
                blockers.append("missing_born_digital_originating_brief")
            if len(provenance_dates) != 1:
                blockers.append("born_digital_provenance_date_count_invalid")
            elif not valid_iso_date(provenance_dates[0]):
                blockers.append("missing_or_invalid_born_digital_provenance_date")
            if len(provenance_authorities) != 1:
                blockers.append("born_digital_provenance_authority_count_invalid")
            elif is_placeholder(provenance_authorities[0]):
                blockers.append("missing_born_digital_provenance_authority")

    chapters = chapter_files(root, "chapters")
    drafts = chapter_files(root, "drafts")
    blockers.extend(
        f"invalid_chapter_filename:{name}"
        for name in invalid_direct_markdown_filenames(root, "chapters")
    )
    blockers.extend(
        f"invalid_draft_filename:{name}"
        for name in invalid_direct_markdown_filenames(
            root, "drafts", {"00-draft-state.md"}
        )
    )
    numbers = [number for number, _ in chapters]
    draft_numbers = [number for number, _ in drafts]
    waterline_path = root / "data" / "08-archive-waterline.md"
    waterline_text = read_utf8(waterline_path) if waterline_path.is_file() else ""
    adopted_value = named_value(
        waterline_text, "current_workflow_adopted_chapters"
    )
    parsed_adopted = parse_adopted_chapters(adopted_value)
    recorded_adopted_numbers: set[int] = parsed_adopted or set()
    workflow_adopted_numbers: set[int] = set(recorded_adopted_numbers)
    legacy_v1_value = named_value(
        waterline_text, "legacy_writer_input_v1_chapters"
    )
    parsed_legacy_v1 = (
        parse_adopted_chapters(legacy_v1_value)
        if legacy_v1_value is not None
        else set()
    )
    legacy_v1_numbers: set[int] = parsed_legacy_v1 or set()
    live_candidate_through: int | None = None
    pending_adopted_numbers: set[int] = set()
    changed_locked_candidate_numbers: set[int] = set()
    if waterline_path.is_file() and parsed_adopted is None:
        blockers.append("missing_or_invalid_current_workflow_adopted_chapters")
    if legacy_v1_value is not None and parsed_legacy_v1 is None:
        blockers.append("invalid_legacy_writer_input_v1_chapters")
    for legacy_v1_number in sorted(legacy_v1_numbers):
        chapter_id = f"C{legacy_v1_number:03d}"
        legacy_brief = root / "briefs" / f"{chapter_id}-execution-brief.md"
        if legacy_v1_number not in numbers:
            blockers.append(f"legacy_writer_input_v1_chapter_not_locked:{chapter_id}")
        elif not legacy_brief.is_file():
            blockers.append(f"legacy_writer_input_v1_brief_missing:{chapter_id}")
    if waterline_path.is_file() and candidate_scope is None:
        blockers.extend(replacement_record_issues(root, waterline_text))
    if candidate_scope is not None:
        candidate_numbers = list(range(candidate_scope[0], candidate_scope[1] + 1))
        if composition_mode != "serial-canon":
            blockers.append("candidate_scope_requires_serial_canon")
        if any(number not in numbers for number in candidate_numbers):
            blockers.append("candidate_scope_chapter_missing")

    blockers.extend(
        validate_forward_gate(
            label="reader_pull_review",
            effective_from=reader_pull_effective_from,
            basis=reader_pull_review_basis,
            locked_numbers=numbers,
            draft_numbers=draft_numbers,
        )
    )
    blockers.extend(
        validate_forward_gate(
            label="narrative_execution_gate",
            effective_from=narrative_execution_gate_effective_from,
            basis=narrative_execution_gate_basis,
            locked_numbers=numbers,
            draft_numbers=draft_numbers,
        )
    )
    strict_reader_pull_from = (
        max(reader_pull_effective_from, narrative_execution_gate_effective_from)
        if reader_pull_effective_from is not None
        and narrative_execution_gate_effective_from is not None
        else None
    )
    route_validation_effective_from = narrative_execution_gate_effective_from
    latest_workflow_gate = max(
        chapter
        for chapter in (
            reader_pull_effective_from,
            narrative_execution_gate_effective_from,
        )
        if chapter is not None
    ) if any(
        chapter is not None
        for chapter in (
            reader_pull_effective_from,
            narrative_execution_gate_effective_from,
        )
    ) else None
    if candidate_scope is not None and waterline_path.is_file():
        (
            anchor_issues,
            live_candidate_through,
            anchored_adopted,
            pending_adopted_numbers,
            changed_locked_candidate_numbers,
        ) = candidate_live_anchor_issues(
            root,
            numbers=numbers,
            candidate_scope=candidate_scope,
            candidate_waterline_text=waterline_text,
            promotion_ready=args.promotion_ready,
            adoption_cutoff=latest_workflow_gate,
        )
        blockers.extend(anchor_issues)
        if (
            anchored_adopted is not None
            and anchored_adopted != recorded_adopted_numbers
        ):
            blockers.append("candidate_adopted_chapters_parse_inconsistent")
        workflow_adopted_numbers.update(pending_adopted_numbers)
    available_working_numbers = set(numbers + draft_numbers)
    for number in sorted(recorded_adopted_numbers):
        if number not in available_working_numbers:
            blockers.append(f"adopted_chapter_not_found:C{number:03d}")

    if source_mode == "imported-manuscript" and not chapters and not drafts:
        blockers.append("no_normalized_chapter_files")
    if numbers and numbers != list(range(numbers[0], numbers[-1] + 1)):
        blockers.append("chapter_number_gap")
    if chapters and numbers[0] != 1:
        warnings.append(f"first_chapter_is_C{numbers[0]:03d}")
    if draft_numbers and draft_numbers != list(range(draft_numbers[0], draft_numbers[-1] + 1)):
        blockers.append("draft_number_gap")
    if drafts and not chapters and draft_numbers[0] != 1:
        warnings.append(f"first_draft_is_C{draft_numbers[0]:03d}")

    overlapping_numbers = sorted(set(numbers) & set(draft_numbers))
    if overlapping_numbers:
        blockers.append(
            "draft_overlaps_locked_canon:"
            + ",".join(f"C{number:03d}" for number in overlapping_numbers)
        )
    if chapters and drafts and draft_numbers[0] != numbers[-1] + 1:
        blockers.append(
            f"draft_boundary_gap:C{numbers[-1]:03d}_to_C{draft_numbers[0]:03d}"
        )
    if composition_mode == "serial-canon" and drafts:
        blockers.append("draft_chapters_present_in_serial_canon")

    checkpoint_eligible_numbers: set[int] = set()
    deferred_review_numbers: set[int] = set()
    if args.working_checkpoint:
        checkpoint_issues, checkpoint_eligible_numbers = working_checkpoint_scope_issues(
            root,
            rules_text=rules_text,
            composition_mode=composition_mode,
            cadence=working_review_cadence,
            chapters=chapters,
            drafts=drafts,
            authorized_draft_range=authorized_draft_range,
            candidate_requested=args.candidate_scope is not None or candidate_location,
            promotion_ready=args.promotion_ready,
            initialize_legacy_root=args.initialize_legacy_root,
        )
        blockers.extend(checkpoint_issues)

    if composition_mode == "provisional-manuscript":
        if not (root / "drafts").is_dir():
            blockers.append("missing_directory:drafts")
        draft_state_path = root / "drafts" / "00-draft-state.md"
        if not draft_state_path.is_file():
            blockers.append("missing_draft_state")
        else:
            draft_state = read_utf8(draft_state_path)
            expected_canon_base = numbers[-1] if numbers else 0
            blockers.extend(
                draft_state_control_issues(
                    draft_state,
                    expected_canon_base=expected_canon_base,
                    drafts=drafts,
                )
            )
            rows, duplicate_rows = draft_state_rows(draft_state)
            blockers.extend(draft_state_table_header_issues(draft_state))
            blockers.extend(f"duplicate_draft_state_row:C{number:03d}" for number in duplicate_rows)
            expected_numbers = set(draft_numbers)
            unexpected_rows = sorted(set(rows) - expected_numbers)
            blockers.extend(f"draft_state_row_without_draft:C{number:03d}" for number in unexpected_rows)

            if drafts:
                expected_range = (draft_numbers[0], draft_numbers[-1])
                if authorized_draft_range and not (
                    authorized_draft_range[0] <= expected_range[0]
                    and expected_range[1] <= authorized_draft_range[1]
                ):
                    blockers.append("drafts_outside_authorized_range")

            for number, path in drafts:
                chapter_id = f"C{number:03d}"
                row = rows.get(number)
                if row is None:
                    blockers.append(f"draft_missing_from_state:{chapter_id}")
                    continue
                blockers.extend(
                    provisional_draft_row_issues(
                        root,
                        number=number,
                        path=path,
                        row=row,
                        reader_pull_effective_from=reader_pull_effective_from,
                        allow_deferred_reviews=number in checkpoint_eligible_numbers,
                    )
                )
                if len(row) == 6 and number in checkpoint_eligible_numbers:
                    tokens = {
                        token.strip().lower().replace("_", "-")
                        for token in row[4].replace("`", "").split(";")
                        if token.strip()
                    }
                    if tokens == deferred_draft_review_tokens(
                        reader_pull_effective_from is not None
                        and number >= reader_pull_effective_from
                    ):
                        deferred_review_numbers.add(number)

            blockers.extend(
                provisional_freeze_issues(
                    root,
                    draft_state=draft_state,
                    freeze_kind=freeze_kind,
                    chapters=chapters,
                    drafts=drafts,
                    configured_freeze_range=configured_freeze_range,
                )
            )

    manifest_path = root / "manifest" / "chapter-hashes.sha256"
    manifest, invalid_manifest_lines = load_manifest(manifest_path)
    if not manifest_path.is_file():
        blockers.append("missing_hash_manifest")
    blockers.extend(f"invalid_manifest:{line}" for line in invalid_manifest_lines)
    expected_chapter_manifest_paths = [
        path.relative_to(root).as_posix() for _, path in chapters
    ]
    if manifest_path.is_file() and list(manifest) != expected_chapter_manifest_paths:
        blockers.append("chapter_manifest_not_exact_sorted_list")

    hashes_to_chapters: dict[str, list[str]] = defaultdict(list)
    hash_mismatches = []
    missing_hashes = []
    for number, path in chapters:
        relative = path.relative_to(root).as_posix()
        actual = sha256(path)
        expected = manifest_hash_for(manifest, relative)
        hashes_to_chapters[actual].append(f"C{number:03d}")
        if expected is None:
            missing_hashes.append(relative)
        elif expected != actual:
            hash_mismatches.append(relative)
    blockers.extend(f"chapter_missing_from_manifest:{path}" for path in missing_hashes)
    blockers.extend(f"chapter_hash_mismatch:{path}" for path in hash_mismatches)

    exact_duplicate_chapters = [items for items in hashes_to_chapters.values() if len(items) > 1]
    blockers.extend("exact_duplicate_chapters:" + ",".join(items) for items in exact_duplicate_chapters)
    actual_chapter_paths = {path.relative_to(root).as_posix() for _, path in chapters}
    for manifest_entry in manifest:
        if manifest_entry not in actual_chapter_paths:
            blockers.append(f"manifest_entry_without_chapter:{manifest_entry}")

    draft_manifest_path = root / "manifest" / "draft-hashes.sha256"
    draft_hashes_to_chapters: dict[str, list[str]] = defaultdict(list)
    if composition_mode == "provisional-manuscript":
        draft_manifest, invalid_draft_manifest_lines = load_manifest(draft_manifest_path)
        if not draft_manifest_path.is_file():
            blockers.append("missing_draft_hash_manifest")
        blockers.extend(
            f"invalid_draft_manifest:{line}" for line in invalid_draft_manifest_lines
        )
        expected_draft_manifest_paths = [
            path.relative_to(root).as_posix() for _, path in drafts
        ]
        if draft_manifest_path.is_file() and list(draft_manifest) != expected_draft_manifest_paths:
            blockers.append("draft_manifest_not_exact_sorted_list")
        for number, path in drafts:
            relative = path.relative_to(root).as_posix()
            actual = sha256(path)
            expected = manifest_hash_for(draft_manifest, relative)
            draft_hashes_to_chapters[actual].append(f"D-C{number:03d}")
            if expected is None:
                blockers.append(f"draft_missing_from_manifest:{relative}")
            elif expected != actual:
                blockers.append(f"draft_hash_mismatch:{relative}")

        exact_duplicate_drafts = [
            items for items in draft_hashes_to_chapters.values() if len(items) > 1
        ]
        blockers.extend(
            "exact_duplicate_drafts:" + ",".join(items)
            for items in exact_duplicate_drafts
        )
        actual_draft_paths = {path.relative_to(root).as_posix() for _, path in drafts}
        for manifest_entry in draft_manifest:
            if manifest_entry not in actual_draft_paths:
                blockers.append(f"draft_manifest_entry_without_draft:{manifest_entry}")

        canonical_hashes = set(hashes_to_chapters)
        duplicated_across_locks = canonical_hashes & set(draft_hashes_to_chapters)
        for digest in sorted(duplicated_across_locks):
            blockers.append(
                "draft_duplicates_locked_chapter:"
                + ",".join(hashes_to_chapters[digest] + draft_hashes_to_chapters[digest])
            )

    factual_sections = ledger_sections(root / "data" / "04-chapter-ledger.md")
    narrative_sections = ledger_sections(root / "data" / "11-narrative-pattern-ledger.md")
    blockers.extend(
        f"duplicate_factual_ledger_heading:C{number:03d}"
        for number in duplicate_heading_numbers(
            root / "data" / "04-chapter-ledger.md", LEDGER_HEADING_RE
        )
    )
    blockers.extend(
        f"duplicate_narrative_ledger_heading:C{number:03d}"
        for number in duplicate_heading_numbers(
            root / "data" / "11-narrative-pattern-ledger.md", LEDGER_HEADING_RE
        )
    )
    for number in numbers:
        chapter_id = f"C{number:03d}"
        factual = factual_sections.get(number)
        if factual is None:
            blockers.append(f"missing_factual_ledger_entry:C{number:03d}")
        else:
            required_factual = {
                "time_location": ("Time and location:", "时间与地点:"),
                "key_events": ("Key events:", "关键事件:"),
                "closing_state": ("Closing state and next constraint:", "收束状态与下一约束:"),
                "evidence": ("Evidence:", "证据:"),
            }
            for field, aliases in required_factual.items():
                values = inline_values(factual, aliases)
                if len(values) != 1:
                    blockers.append(f"factual_ledger_field_count_invalid:{chapter_id}:{field}")
                    continue
                value = values[0]
                if is_placeholder(value):
                    blockers.append(f"empty_factual_ledger_field:{chapter_id}:{field}")
                elif field == "evidence" and not re.search(
                    rf"(?<!\w){chapter_id}(?!\w)", value, re.IGNORECASE
                ):
                    blockers.append(f"factual_ledger_evidence_mismatch:{chapter_id}")

    # Controlling drafts need longitudinal analysis before canon promotion;
    # factual archive entries remain required only for canonical chapters.
    for number in sorted(set(numbers + draft_numbers)):
        chapter_id = f"C{number:03d}"
        narrative = narrative_sections.get(number)
        if narrative is None:
            blockers.append(f"missing_narrative_ledger_entry:C{number:03d}")
        else:
            compact_shape_present = bool(
                inline_values(
                    narrative,
                    ("Constitution route and chapter function:",),
                )
            )
            uses_current_workflow = (
                narrative_execution_gate_effective_from is not None
                and number >= narrative_execution_gate_effective_from
            ) or number in workflow_adopted_numbers
            if uses_current_workflow:
                compact_fields = {
                    "constitution_function": ("Constitution route and chapter function:",),
                    "prior_link_carrier": ("Link from prior material and dominant continuity carrier:",),
                    "character_pressure_signature": ("Character-pressure signature:",),
                    "surface_narrative_signature": ("Surface narrative signature:",),
                    "deep_solution_signature": ("Deep-solution signature:",),
                    "reader_return_signature": ("Reader-return signature:",),
                    "carryover_promise_relation": ("Carryover and promise relation:",),
                    "recurrence_comparison": (
                        "Recurrence classification, transformed dimension, and recent counterevidence:",
                    ),
                    "narrator_voice_pattern": (
                        "Narrator or voice pattern only when longitudinally material; otherwise `None—not active under the approved constitution — <brief reason>`:",
                    ),
                    "evidence_review_paths": ("Evidence and current review paths:",),
                    "status": ("Status:",),
                }
                compact_values: dict[str, str | None] = {}
                for field, aliases in compact_fields.items():
                    values = inline_values(narrative, aliases)
                    if len(values) != 1:
                        blockers.append(
                            f"narrative_ledger_field_count_invalid:{chapter_id}:{field}"
                        )
                        continue
                    compact_values[field] = values[0]
                    if field not in {
                        "character_pressure_signature",
                        "surface_narrative_signature",
                        "deep_solution_signature",
                        "reader_return_signature",
                        "carryover_promise_relation",
                        "status",
                    }:
                        allows_inactive = field in {
                            "recurrence_comparison",
                            "narrator_voice_pattern",
                        }
                        valid_value = (
                            substantive_or_inactive(values[0])
                            if allows_inactive
                            else substantive_required(values[0])
                        )
                        if not valid_value:
                            blockers.append(
                                f"empty_narrative_ledger_field:{chapter_id}:{field}"
                            )

                signature_specs = (
                    ("character_pressure_signature", CHARACTER_PRESSURE_PARTS),
                    ("surface_narrative_signature", SURFACE_NARRATIVE_PARTS),
                    ("deep_solution_signature", DEEP_SOLUTION_PARTS),
                    ("reader_return_signature", READER_RETURN_PARTS),
                    ("carryover_promise_relation", CARRYOVER_PROMISE_PARTS),
                )
                for field, parts in signature_specs:
                    if field in compact_values and not valid_pipe_signature(
                        compact_values[field], parts
                    ):
                        blockers.append(
                            f"narrative_ledger_signature_invalid:{chapter_id}:{field}"
                        )
                reader_signature = compact_values.get("reader_return_signature")
                if reader_signature and any(
                    justified_inactive(part.strip())
                    for part in reader_signature.split("|")
                ):
                    blockers.append(f"narrative_ledger_reader_return_inactive:{chapter_id}")

                evidence = compact_values.get("evidence_review_paths")
                if evidence and not re.search(
                    rf"(?<!\w){chapter_id}(?!\w)", evidence, re.IGNORECASE
                ):
                    blockers.append(f"narrative_ledger_evidence_mismatch:{chapter_id}")
                if evidence:
                    expected_review_paths = {
                        f"reviews/{chapter_id}-narrative.md",
                        f"reviews/{chapter_id}-line-voice.md",
                    }
                    if (
                        number in workflow_adopted_numbers
                        or (
                            reader_pull_effective_from is not None
                            and number >= reader_pull_effective_from
                        )
                    ):
                        expected_review_paths.add(f"reviews/{chapter_id}-reader-pull.md")
                    for review_path in sorted(expected_review_paths):
                        if review_path not in evidence:
                            blockers.append(
                                f"narrative_ledger_review_path_missing:{chapter_id}:{review_path}"
                            )
                status = compact_values.get("status")
                if status is not None and status.upper() != "ANALYSIS":
                    blockers.append(f"invalid_narrative_ledger_status:{chapter_id}")
            else:
                required_narrative = {
                    "dominant_pressure": (
                        "Dominant pressure or dramatic question:",
                        "Pressure, pursuit, stake, resistance, or inertia:",
                        "主导压力或叙事问题:",
                    ),
                    "pattern_signature": (
                        "Pattern signature:",
                        "Conflict signature:",
                        "模式签名:",
                        "冲突签名:",
                    ),
                    "evidence": ("Evidence:", "证据:"),
                    "status": ("Status:", "状态:"),
                }
                if (
                    reader_pull_effective_from is not None
                    and number >= reader_pull_effective_from
                ):
                    required_narrative.update(
                        {
                            "reader_return": (
                                "Dominant reader-return contribution:",
                                "主导读者回返贡献:",
                            ),
                            "continuation_desire_or_cadence": (
                                "Immediate continuation desire, desired return, or approved complete cadence:",
                                "即时续读欲望、期待的回返体验或获批的完整收束:",
                            ),
                            "reader_payoff": (
                                "Payoff, reframe, protected experience, or deliberately deferred debt:",
                                "回报、重构、受保护体验或有意延迟的债务:",
                            ),
                            "attention_counterevidence": (
                                "Attention drag, generic task remainder, or counterevidence:",
                                "注意力拖累、泛化任务余项或反证:",
                            ),
                        }
                    )
                for field, aliases in required_narrative.items():
                    values = inline_values(narrative, aliases)
                    if len(values) != 1:
                        blockers.append(
                            f"narrative_ledger_field_count_invalid:{chapter_id}:{field}"
                        )
                        continue
                    value = values[0]
                    if is_placeholder(value):
                        blockers.append(
                            f"empty_narrative_ledger_field:{chapter_id}:{field}"
                        )
                    elif field == "evidence" and not re.search(
                        rf"(?<!\w){chapter_id}(?!\w)", value, re.IGNORECASE
                    ):
                        blockers.append(f"narrative_ledger_evidence_mismatch:{chapter_id}")
                    elif field == "status" and value.upper() != "ANALYSIS":
                        blockers.append(f"invalid_narrative_ledger_status:{chapter_id}")
            if (
                compact_shape_present
                and narrative_execution_gate_effective_from is not None
                and number < narrative_execution_gate_effective_from
                and number not in workflow_adopted_numbers
            ):
                blockers.append(f"pre_gate_compact_chapter_not_adopted:{chapter_id}")

    writer_input_digests: dict[int, str | None] = {}
    candidate_writer_numbers = (
        changed_locked_candidate_numbers
        | {
            number
            for number in numbers
            if live_candidate_through is not None
            and number > live_candidate_through
        }
        if candidate_scope is not None
        else None
    )
    for number, _ in chapters + drafts:
        current_workflow = (
            narrative_execution_gate_effective_from is not None
            and number >= narrative_execution_gate_effective_from
        ) or number in workflow_adopted_numbers
        if not current_workflow:
            continue
        chapter_id = f"C{number:03d}"
        expected_brief_name = f"{chapter_id}-execution-brief.md"
        for parallel in sorted((root / "briefs").glob(f"{chapter_id}-execution-brief*.md")):
            if parallel.name != expected_brief_name:
                blockers.append(
                    f"parallel_current_execution_brief:{chapter_id}:{parallel.name}"
                )
        brief_issues, writer_digest = execution_brief_issues(
            root,
            chapter_number=number,
            candidate_writer_numbers=candidate_writer_numbers,
            candidate_scope=candidate_scope,
            candidate_replacement_numbers=changed_locked_candidate_numbers,
            allow_legacy_v1=legacy_v1_compatibility_allowed(
                number,
                legacy_v1_numbers,
                workflow_adopted_numbers,
            ),
        )
        blockers.extend(brief_issues)
        writer_input_digests[number] = writer_digest

    blockers.extend(
        review_report_issues(
            root,
            chapters + drafts,
            narrative_execution_gate_effective_from,
            reader_pull_effective_from,
            strict_reader_pull_from,
            workflow_adopted_numbers,
            writer_input_digests,
            candidate_scope,
            changed_locked_candidate_numbers,
            deferred_review_numbers,
        )
    )

    workflow_gate_baseline: dict[str, str | int] | None = None
    canonical_through = numbers[-1] if numbers else 0
    if waterline_path.is_file():
        for field in (
            "source_audit_status",
            "normalized_source_sha256",
            "verified_through",
            "canon_approval_scope",
            "canon_approval_recorded_on",
            "workflow_gate_baseline",
            "current_workflow_adopted_chapters",
            "legacy_writer_input_v1_chapters",
            "legacy_root_initial_validation",
            "latest_required_continuity_audit",
            "latest_required_continuity_audit_sha256",
            "latest_required_continuity_audit_base",
            "latest_required_continuity_audit_through",
            "latest_required_continuity_audit_verdict",
        ):
            if len(named_values(waterline_text, field)) > 1:
                blockers.append(f"duplicate_waterline_field:{field}")
        workflow_gate_baseline_value = named_value(
            waterline_text, "workflow_gate_baseline"
        )
        workflow_gate_baseline = parse_workflow_gate_baseline(
            workflow_gate_baseline_value
        )
        if workflow_gate_baseline is None:
            blockers.append("missing_or_invalid_workflow_gate_baseline")
        else:
            if not gate_baseline_matches(
                current_basis=reader_pull_review_basis,
                current_chapter=reader_pull_effective_from,
                baseline_basis=str(workflow_gate_baseline["reader_basis"]),
                baseline_chapter=int(workflow_gate_baseline["reader_chapter"]),
            ):
                blockers.append("reader_pull_gate_weakens_or_conflicts_with_baseline")
            if not gate_baseline_matches(
                current_basis=narrative_execution_gate_basis,
                current_chapter=narrative_execution_gate_effective_from,
                baseline_basis=str(workflow_gate_baseline["narrative_basis"]),
                baseline_chapter=int(workflow_gate_baseline["narrative_chapter"]),
            ):
                blockers.append(
                    "narrative_execution_gate_weakens_or_conflicts_with_baseline"
                )
        recorded_source_status = named_value(waterline_text, "source_audit_status")
        if source_mode == "imported-manuscript":
            if is_placeholder(recorded_source_status):
                blockers.append("missing_waterline_source_audit_status")
            elif source_audit_status and recorded_source_status.lower() != source_audit_status:
                blockers.append("waterline_source_audit_status_mismatch")
            recorded_normalized_hash = named_value(
                waterline_text, "normalized_source_sha256"
            )
            if normalized_source_hash and recorded_normalized_hash != normalized_source_hash:
                blockers.append("waterline_normalized_source_hash_mismatch")
        elif source_mode == "born-digital":
            if recorded_source_status is None or recorded_source_status.upper() != "NOT-APPLICABLE":
                blockers.append("invalid_born_digital_source_audit_status")
            if named_values(waterline_text, "normalized_source_sha256"):
                blockers.append("born_digital_normalized_source_hash_forbidden")

        waterline_matches = list(WATERLINE_RE.finditer(waterline_text))
        if len(waterline_matches) != 1:
            blockers.append("missing_verified_through")
        else:
            recorded_waterline = int(waterline_matches[0].group("number"))
            expected_waterline = numbers[-1] if numbers else 0
            if candidate_scope is None and recorded_waterline != expected_waterline:
                blockers.append(
                    f"waterline_mismatch:C{recorded_waterline:03d}_vs_C{expected_waterline:03d}"
                )
            elif candidate_scope is not None:
                canonical_through = (
                    expected_waterline
                    if args.promotion_ready
                    else live_candidate_through or 0
                )

        if canonical_through > 0:
            approval_scope = parse_chapter_range(
                named_value(waterline_text, "canon_approval_scope")
            )
            expected_scope = (numbers[0], canonical_through)
            if approval_scope != expected_scope:
                blockers.append("canon_approval_scope_mismatch")
            if not valid_iso_date(
                named_value(waterline_text, "canon_approval_recorded_on")
            ):
                blockers.append("missing_or_invalid_canon_approval_recorded_on")
        elif candidate_scope is not None and (
            named_value(waterline_text, "canon_approval_scope") is not None
            or named_value(waterline_text, "canon_approval_recorded_on") is not None
        ):
            blockers.append("candidate_preapproval_claims_nonexistent_canon")

        latest_audit_blockers, latest_audit_warnings = (
            latest_continuity_audit_issues(
                root,
                waterline_text=waterline_text,
                last_working_chapter=canonical_through,
                working_frontier=max(numbers + draft_numbers, default=0),
                interval=continuity_audit_interval,
                narrative_execution_gate_effective_from=(
                    narrative_execution_gate_effective_from
                ),
                initialize_legacy_root=args.initialize_legacy_root,
                candidate_replacement_numbers=(
                    changed_locked_candidate_numbers
                    if candidate_scope is not None
                    else None
                ),
            )
        )
        blockers.extend(latest_audit_blockers)
        warnings.extend(latest_audit_warnings)

    active_module_artifacts: set[str] = set()
    contract_path = root / "data" / "09-narrative-contract.md"
    if contract_path.is_file():
        contract = read_utf8(contract_path)
        status_matches = list(CONTRACT_STATUS_RE.finditer(contract))
        if len(status_matches) != 1:
            blockers.append("missing_or_invalid_narrative_contract_status")
        elif status_matches[0].group("status").upper() != "APPROVED":
            blockers.append(
                f"narrative_contract_not_approved:{status_matches[0].group('status').upper()}"
            )
        approval_dates = inline_values(contract, ("Approved on:", "批准日期:"))
        if len(approval_dates) != 1 or not valid_iso_date(approval_dates[0]):
            blockers.append("missing_or_invalid_narrative_contract_approval_date")
        for key, aliases in NARRATIVE_CONTRACT_FIELDS:
            values = inline_values(contract, aliases)
            if len(values) != 1:
                blockers.append(f"narrative_contract_field_count_invalid:{key}")
            elif key in CONTRACT_REQUIRED_ACTIVE_KEYS and not substantive_required(
                values[0]
            ):
                blockers.append(f"narrative_contract_required_field_inactive:{key}")
            elif key not in CONTRACT_REQUIRED_ACTIVE_KEYS and is_placeholder(values[0]):
                blockers.append(f"missing_or_empty_narrative_contract_field:{key}")

        engine_verdict = inline_value(
            contract,
            (
                "story_engine_verdict:",
                "Story-engine verdict:",
                "Story engine verdict:",
                "故事发动机结论:",
            ),
        )
        if not viable_story_engine_verdict(engine_verdict):
            blockers.append("narrative_contract_story_engine_not_viable")
        engine_evidence = inline_value(
            contract,
            (
                "story_engine_evidence:",
                "Story-engine evidence:",
                "Story engine evidence:",
                "故事发动机证据:",
            ),
        )
        if not substantive_story_engine_support(engine_evidence):
            blockers.append("narrative_contract_story_engine_evidence_invalid")
        engine_counterevidence = inline_value(
            contract,
            (
                "story_engine_counterevidence:",
                "Story-engine counterevidence or falsifier:",
                "Story engine counterevidence or falsifier:",
                "故事发动机反证或证伪条件:",
            ),
        )
        if not substantive_story_engine_support(engine_counterevidence):
            blockers.append("narrative_contract_story_engine_counterevidence_invalid")

        contract_composition = inline_value(
            contract,
            ("composition_authority:", "Composition mode and source:", "创作模式与授权来源:"),
        )
        if composition_mode and contract_composition and composition_mode not in contract_composition:
            blockers.append("narrative_contract_composition_mode_mismatch")
        if source_mode and contract_composition and source_mode not in contract_composition:
            blockers.append("narrative_contract_source_mode_mismatch")

        contract_direction_scope = inline_value(
            contract,
            (
                "current_direction_scope:",
                "Current direction scope mirrored from project rules:",
                "当前方向范围（镜像项目规则）:",
            ),
        )
        rules_direction_scope = named_value(rules_text, "current_direction_scope")
        if (
            contract_direction_scope is not None
            and rules_direction_scope is not None
            and contract_direction_scope.strip() != rules_direction_scope.strip()
        ):
            blockers.append("narrative_contract_direction_scope_mismatch")
        contract_direction_date = inline_value(
            contract,
            (
                "current_direction_approved_on:",
                "Current direction approved on mirrored from project rules:",
                "当前方向批准日期（镜像项目规则）:",
            ),
        )
        rules_direction_date = named_value(rules_text, "current_direction_approved_on")
        if not valid_iso_date(contract_direction_date):
            blockers.append("narrative_contract_direction_date_invalid")
        elif (
            rules_direction_date is not None
            and contract_direction_date.strip() != rules_direction_date.strip()
        ):
            blockers.append("narrative_contract_direction_date_mismatch")

        rows, duplicate_module_rows = module_rows(contract)
        for duplicate_module in duplicate_module_rows:
            safe_name = re.sub(r"[^a-z0-9]+", "-", duplicate_module.lower()).strip("-")
            blockers.append(f"duplicate_optional_module_registry_row:{safe_name}")
        for missing_module in sorted(EXPECTED_MODULES - set(rows)):
            safe_name = re.sub(r"[^a-z0-9]+", "-", missing_module.lower()).strip("-")
            blockers.append(f"missing_optional_module_registry_row:{safe_name}")
        for module_name, cells in rows.items():
            safe_name = re.sub(r"[^a-z0-9]+", "-", module_name.lower()).strip("-")
            state = cells[1].upper()
            reason = cells[2]
            artifact = cells[3]
            trigger_or_cadence = cells[4]
            if state not in VALID_MODULE_STATES:
                blockers.append(f"invalid_optional_module_state:{safe_name}:{state or 'missing'}")
                continue
            if is_placeholder(reason):
                blockers.append(f"optional_module_missing_reason:{safe_name}")
            if is_placeholder(trigger_or_cadence):
                blockers.append(f"optional_module_missing_review_trigger_or_cadence:{safe_name}")
            if state != "ACTIVE":
                continue
            if is_placeholder(artifact) or artifact.upper() in {"N/A", "NOT-APPLICABLE"}:
                blockers.append(f"active_module_missing_artifact:{safe_name}")
                continue
            artifact_path = (root / artifact).resolve()
            try:
                artifact_path.relative_to(root)
            except ValueError:
                blockers.append(f"active_module_artifact_outside_project:{safe_name}")
                continue
            if not artifact_path.is_file():
                blockers.append(f"active_module_artifact_not_found:{safe_name}:{artifact}")
            else:
                active_module_artifacts.add(artifact_path.relative_to(root).as_posix())

    blockers.extend(
        navigation_issues(
            root,
            source_mode=source_mode,
            composition_mode=composition_mode,
            active_module_artifacts=active_module_artifacts,
        )
    )

    arc_path = root / "data" / "10-arc-ledger.md"
    if arc_path.is_file() and (chapters or drafts):
        arc_text = read_utf8(arc_path)
        blockers.extend(
            f"duplicate_arc_ledger_heading:A{number:03d}"
            for number in duplicate_heading_numbers(arc_path, ARC_HEADING_RE)
        )
        arcs = arc_sections(arc_path)
        if not arcs:
            warnings.append("no_arc_ledger_entry")
        arc_ranges: dict[int, tuple[int, int]] = {}
        for arc_number, section in arcs.items():
            arc_id = f"A{arc_number:03d}"
            planned_values = inline_values(section, ("Planned range:", "计划范围:"))
            if len(planned_values) != 1:
                blockers.append(f"arc_planned_range_count_invalid:{arc_id}")
                continue
            planned_range = parse_chapter_range(planned_values[0])
            if planned_range is None:
                blockers.append(f"arc_planned_range_invalid:{arc_id}")
                continue
            arc_ranges[arc_number] = planned_range

        used_arc_numbers: set[int] = set()
        if route_validation_effective_from is not None:
            prospective_numbers = sorted(
                number
                for number in set(numbers + draft_numbers)
                if number >= route_validation_effective_from
            )
            for chapter_number in prospective_numbers:
                covering = [
                    arc_number
                    for arc_number, (start, end) in arc_ranges.items()
                    if start <= chapter_number <= end
                ]
                if not covering:
                    blockers.append(
                        f"effective_chapter_not_covered_by_arc:C{chapter_number:03d}"
                    )
                elif len(covering) > 1:
                    blockers.append(
                        "arc_coverage_ambiguous:"
                        f"C{chapter_number:03d}:"
                        + ",".join(f"A{arc_number:03d}" for arc_number in covering)
                    )
                used_arc_numbers.update(covering)

            for arc_number in sorted(used_arc_numbers):
                section = arcs[arc_number]
                planned_range = arc_ranges[arc_number]
                route_values = inline_values(
                    section,
                    (
                        "Route-comparison artifact and selected route:",
                        "路线比较工件与已选路线:",
                    ),
                )
                arc_id = f"A{arc_number:03d}"
                current_direction_range = parse_chapter_range(
                    named_value(rules_text, "current_direction_scope")
                )
                if candidate_scope is not None and current_direction_range is not None and not (
                    current_direction_range[0] <= planned_range[0]
                    and current_direction_range[1] >= planned_range[1]
                ):
                    blockers.append(
                        f"candidate_arc_outside_current_direction_scope:{arc_id}"
                    )
                strict_route = (
                    narrative_execution_gate_effective_from is not None
                    and planned_range[1] >= narrative_execution_gate_effective_from
                    and any(
                        planned_range[0] <= number <= planned_range[1]
                        and number >= narrative_execution_gate_effective_from
                        for number in set(numbers + draft_numbers)
                    )
                )
                if strict_route:
                    blockers.extend(
                        strict_arc_plan_issues(
                            root,
                            section,
                            arc_id,
                            evidence_root=(
                                root.parent.parent
                                if candidate_scope is not None
                                else root
                            ),
                        )
                    )
                ledger_authority = inline_values(
                    section, ("Approval state and authority:",)
                )
                if len(ledger_authority) == 1:
                    blockers.extend(
                        delegated_arc_authority_issues(
                            rules_text,
                            planned_range=planned_range,
                            approval_value=ledger_authority[0],
                            arc_id=arc_id,
                        )
                    )
                if len(route_values) != 1 or is_placeholder(route_values[0]):
                    blockers.append(f"arc_route_decision_missing:{arc_id}")
                    continue
                route_value = route_values[0].strip().strip("`").strip()
                no_freedom = re.fullmatch(
                    r"(?is)NONE\s*(?:—|–|-)\s*"
                    r"(?:no (?:meaningful|material) route freedom|"
                    r"无(?:实质|有意义的)路线自由)\s*(?:—|–|-|:|：)\s*(?P<reason>.+)",
                    route_value,
                )
                if no_freedom:
                    if is_placeholder(no_freedom.group("reason")):
                        blockers.append(f"arc_no_route_freedom_reason_missing:{arc_id}")
                    continue

                expected_route_path = f"briefs/{arc_id}-route-comparison.md"
                route_decision = re.fullmatch(
                    re.escape(expected_route_path)
                    + r"\s*(?:—|–|-|:|：)\s*(?P<selection>.+)",
                    route_value,
                    re.IGNORECASE | re.DOTALL,
                )
                if not route_decision or is_placeholder(route_decision.group("selection")):
                    blockers.append(f"arc_route_decision_invalid:{arc_id}")
                    continue
                ledger_selection = re.sub(
                    r"\s+", " ", route_decision.group("selection").strip().strip("`")
                )
                if re.search(
                    r"(?i)AUTHOR_DECISION_REQUIRED|\bPROPOSED\b|\bPENDING\b",
                    ledger_selection,
                ):
                    blockers.append(f"arc_route_not_approved:{arc_id}")
                route_artifact = root / expected_route_path
                if not route_artifact.is_file():
                    blockers.append(f"arc_route_artifact_not_found:{arc_id}")
                    continue
                route_text = read_utf8(route_artifact)
                if strict_route:
                    blockers.extend(
                        strict_route_candidate_issues(
                            root,
                            route_text,
                            arc_id,
                            planned_range,
                            evidence_root=(
                                root.parent.parent
                                if candidate_scope is not None
                                else root
                            ),
                        )
                    )
                selected = inline_values(
                    route_text, ("Selected route or author decision required:",)
                )
                authority = inline_values(
                    route_text, ("Approval state and authority:",)
                )
                if len(selected) != 1 or is_placeholder(selected[0]):
                    blockers.append(f"arc_route_artifact_selection_missing:{arc_id}")
                elif re.search(
                    r"(?i)AUTHOR_DECISION_REQUIRED|\bPROPOSED\b|\bPENDING\b",
                    selected[0],
                ):
                    blockers.append(f"arc_route_artifact_selection_unresolved:{arc_id}")
                else:
                    artifact_selection = re.sub(
                        r"\s+", " ", selected[0].strip().strip("`")
                    )
                    if artifact_selection.casefold() != ledger_selection.casefold():
                        blockers.append(f"arc_route_selection_mismatch:{arc_id}")
                if len(authority) != 1 or is_placeholder(authority[0]):
                    blockers.append(f"arc_route_artifact_authority_missing:{arc_id}")
                else:
                    blockers.extend(
                        f"{issue}:{arc_id}"
                        for issue in approval_authority_issues(
                            authority[0], issue_prefix="arc_route_artifact"
                        )
                    )
                    if (
                        len(ledger_authority) == 1
                        and (ledger_authority[0] or "").strip().strip("`")
                        != (authority[0] or "").strip().strip("`")
                    ):
                        blockers.append(
                            f"arc_route_approval_authority_mismatch:{arc_id}"
                        )

        working_paths = {number: path for number, path in chapters + drafts}
        working_number_set = set(working_paths)
        if narrative_execution_gate_effective_from is not None:
            for arc_number, planned_range in sorted(arc_ranges.items()):
                expected_numbers = set(range(planned_range[0], planned_range[1] + 1))
                completed = expected_numbers.issubset(working_number_set)
                intersects_gate = (
                    planned_range[1] >= narrative_execution_gate_effective_from
                )
                if completed and intersects_gate:
                    blockers.extend(
                        boundary_arc_issues(
                            root,
                            arc_id=f"A{arc_number:03d}",
                            section=arcs[arc_number],
                            planned_range=planned_range,
                            working_paths=working_paths,
                        )
                    )

        reviews_dir = root / "reviews"
        if reviews_dir.is_dir():
            for report_path in sorted(reviews_dir.glob("*.md")):
                try:
                    report_text = read_utf8(report_path)
                except UnicodeDecodeError:
                    blockers.append(
                        "review_not_utf8:"
                        f"{report_path.relative_to(root).as_posix()}"
                    )
                    continue
                if named_values(report_text, "Boundary audit verdict"):
                    blockers.append(
                        "competing_boundary_verdict_outside_arc_ledger:"
                        f"{report_path.relative_to(root).as_posix()}"
                    )

    repeated_paragraphs = exact_repeated_paragraphs(chapters + drafts)
    if repeated_paragraphs:
        warnings.append(f"exact_repeated_paragraph_groups:{len(repeated_paragraphs)}")

    report = {
        "project": str(root),
        "source_mode": source_mode,
        "composition_mode": composition_mode,
        "working_review_cadence": working_review_cadence,
        "validation_mode": "working-checkpoint" if args.working_checkpoint else "full",
        "deferred_review_chapters": [
            f"C{number:03d}" for number in sorted(deferred_review_numbers)
        ],
        "candidate_scope": (
            f"C{candidate_scope[0]:03d}-C{candidate_scope[1]:03d}"
            if candidate_scope is not None
            else None
        ),
        "promotion_ready": args.promotion_ready,
        "candidate_pending_adopted_chapters": [
            f"C{number:03d}" for number in sorted(pending_adopted_numbers)
        ],
        "candidate_changed_locked_chapters": [
            f"C{number:03d}" for number in sorted(changed_locked_candidate_numbers)
        ],
        "direction_mode": direction_mode,
        "archive_mode": archive_mode,
        "reader_pull_review_effective_from": (
            f"C{reader_pull_effective_from:03d}"
            if reader_pull_effective_from is not None
            else None
        ),
        "reader_pull_review_basis": reader_pull_review_basis,
        "narrative_execution_gate_effective_from": (
            f"C{narrative_execution_gate_effective_from:03d}"
            if narrative_execution_gate_effective_from is not None
            else None
        ),
        "narrative_execution_gate_basis": narrative_execution_gate_basis,
        "workflow_gate_baseline": workflow_gate_baseline,
        "strict_reader_pull_integrity_from": (
            f"C{strict_reader_pull_from:03d}"
            if strict_reader_pull_from is not None
            else None
        ),
        "route_validation_effective_from": (
            f"C{route_validation_effective_from:03d}"
            if route_validation_effective_from is not None
            else None
        ),
        "status": (
            "blocked" if blockers else "working_checkpoint_pass"
            if args.working_checkpoint else "pass_with_warnings" if warnings else "pass"
        ),
        "chapter_count": len(chapters),
        "draft_count": len(drafts),
        "verified_range": (
            f"C{numbers[0]:03d}-C{canonical_through:03d}"
            if numbers and canonical_through >= numbers[0]
            else None
        ),
        "working_range": (
            f"C{draft_numbers[0]:03d}-C{draft_numbers[-1]:03d}" if draft_numbers else None
        ),
        "blockers": blockers,
        "warnings": warnings,
        "exact_repeated_paragraphs": repeated_paragraphs,
    }

    emit_json_report(report, args.output_json)
    return 1 if blockers else 0


if __name__ == "__main__":
    raise SystemExit(main())
