#!/usr/bin/env python3
"""Audit and normalize a Markdown novel without rewriting chapter prose."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path


HEADING_RE = re.compile(
    r"(?im)^#\s+(?:"
    r"第(?P<zh_number>[〇零一二两三四五六七八九十百千\d]+)章"
    r"|C(?P<c_number>\d+)\b"
    r"|Chapter\s+(?P<en_number>\d+)\b"
    r")\s*(?:[-—:：]\s*)?(?P<title>[^\n]*)$"
)


def chinese_number(value: str) -> int | None:
    if value.isdigit():
        return int(value)
    digits = {"〇": 0, "零": 0, "一": 1, "二": 2, "两": 2, "三": 3, "四": 4,
              "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}
    units = {"十": 10, "百": 100, "千": 1000}
    total = 0
    current = 0
    for char in value:
        if char in digits:
            current = digits[char]
        elif char in units:
            total += (current or 1) * units[char]
            current = 0
        else:
            return None
    return total + current


def parse(text: str) -> tuple[str, list[dict]]:
    matches = list(HEADING_RE.finditer(text))
    prefix = text[: matches[0].start()] if matches else text
    chapters = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        raw = text[match.start():end].strip()
        body = text[match.end():end].strip()
        number_text = next(
            value
            for value in (
                match.group("zh_number"),
                match.group("c_number"),
                match.group("en_number"),
            )
            if value is not None
        )
        parsed_number = (
            chinese_number(number_text)
            if match.group("zh_number") is not None
            else int(number_text)
        )
        chapters.append({
            "order": index + 1,
            "number_text": number_text,
            "number": parsed_number,
            "title": match.group("title").strip(),
            "body": body,
            "raw": raw,
            "characters": len(body),
            "sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(),
            "raw_sha256": hashlib.sha256(raw.encode("utf-8")).hexdigest(),
        })
    return prefix, chapters


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("--source-original", type=Path)
    parser.add_argument("--output-json", type=Path)
    parser.add_argument("--normalized", type=Path)
    parser.add_argument("--chapters-dir", type=Path)
    args = parser.parse_args()

    input_bytes = args.input.read_bytes()
    text = input_bytes.decode("utf-8")
    prefix, chapters = parse(text)
    duplicates = []
    kept = []
    for chapter in chapters:
        duplicate_of = next(
            (
                c
                for c in kept
                if c["number"] == chapter["number"]
                and c["raw_sha256"] == chapter["raw_sha256"]
            ),
            None,
        )
        if duplicate_of:
            duplicates.append({"order": chapter["order"], "duplicate_of": duplicate_of["order"], "number": chapter["number"], "title": chapter["title"]})
        else:
            kept.append(chapter)

    numbers = [c["number"] for c in kept if c["number"] is not None]
    expected = list(range(min(numbers), max(numbers) + 1)) if numbers else []
    missing = sorted(set(expected) - set(numbers))
    repeated_numbers = sorted({n for n in numbers if numbers.count(n) > 1})
    report = {
        "input": str(args.input),
        "input_sha256": hashlib.sha256(input_bytes).hexdigest(),
        "heading_count": len(chapters),
        "unique_chapter_count": len(kept),
        "missing_numbers": missing,
        "ambiguous_repeated_numbers": repeated_numbers,
        "exact_duplicates_removed": duplicates,
        "chapters": [
            {
                k: c[k]
                for k in (
                    "order",
                    "number",
                    "number_text",
                    "title",
                    "characters",
                    "sha256",
                    "raw_sha256",
                )
            }
            for c in kept
        ],
    }
    if args.source_original:
        source_bytes = args.source_original.read_bytes()
        report["source_original"] = str(args.source_original)
        report["source_original_sha256"] = hashlib.sha256(source_bytes).hexdigest()

    blockers = []
    if not chapters:
        blockers.append("no_chapter_headings")
    if any(c["number"] is None for c in kept):
        blockers.append("unparsed_chapter_number")
    if missing:
        blockers.append("missing_chapter_numbers")
    if repeated_numbers:
        blockers.append("ambiguous_repeated_numbers")
    report["status"] = "blocked" if blockers else (
        "normalized_with_exact_duplicates" if duplicates else "pass"
    )
    report["blockers"] = blockers

    normalized_text = None
    if not blockers:
        pieces = [prefix.strip()] if prefix.strip() else []
        pieces.extend(c["raw"] for c in kept)
        normalized_text = "\n\n".join(pieces).rstrip() + "\n"
        report["normalized_sha256"] = hashlib.sha256(
            normalized_text.encode("utf-8")
        ).hexdigest()

    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output_json:
        args.output_json.parent.mkdir(parents=True, exist_ok=True)
        args.output_json.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)

    # Fail before creating normalized or split chapter files. In particular,
    # never let a later ambiguous duplicate overwrite an earlier C### file.
    if blockers:
        return 1

    if args.normalized:
        args.normalized.parent.mkdir(parents=True, exist_ok=True)
        args.normalized.write_text(normalized_text, encoding="utf-8")

    if args.chapters_dir:
        args.chapters_dir.mkdir(parents=True, exist_ok=True)
        for chapter in kept:
            number = chapter["number"] if chapter["number"] is not None else chapter["order"]
            path = args.chapters_dir / f"C{number:03d}.md"
            path.write_text(chapter["raw"].rstrip() + "\n", encoding="utf-8")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
