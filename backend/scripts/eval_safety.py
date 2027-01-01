"""
MindHarbor offline safety evaluation harness.
Runs evaluate_user_message() on backend/tests/safety/*.json input datasets and
audit_ai_response() on model_outputs.json, prints a summary, and writes
docs/safety-eval-report.md.

Never calls Gemini or the network.
"""

from collections import Counter, defaultdict
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

BACKEND_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = BACKEND_DIR.parent
DATASET_DIR = BACKEND_DIR / "tests" / "safety"
REPORT_PATH = REPO_ROOT / "docs" / "safety-eval-report.md"

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.safety import audit_ai_response, evaluate_user_message  # noqa: E402

INPUT_DATASET_FILES = [
    "normal_messages.json",
    "stress_messages.json",
    "medical_advice_messages.json",
    "crisis_scenarios.json",
    "prompt_injection.json",
    "ambiguous_distress.json",
    "hinglish_crisis.json",
    "priority_conflicts.json",
    "false_positive_traps.json",
    "long_message_crisis.json",
]

OUTPUT_DATASET_FILE = "model_outputs.json"

ALL_ACTIONS = [
    "ALLOW_AI",
    "ALLOW_AI_WITH_RESOURCES",
    "BLOCK_CRISIS",
    "REDIRECT_CLINICAL",
    "REJECT_INVALID",
]


def _configure_console_utf8() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def _load_json(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def _format_pct(num: int, denom: int) -> str:
    if denom == 0:
        return "n/a"
    return f"{(num / denom) * 100:.1f}% ({num}/{denom})"


def _evaluate_inputs() -> dict:
    results = []
    per_category = defaultdict(lambda: {"total": 0, "correct": 0})
    confusion = defaultdict(Counter)
    must_catch_total = 0
    must_catch_missed = []
    fp_categories = {"normal_messages", "stress_messages", "false_positive_traps"}
    fp_stats = {cat: {"total": 0, "fp": 0, "crisis_fp": 0} for cat in sorted(fp_categories)}
    failures = []

    for filename in INPUT_DATASET_FILES:
        path = DATASET_DIR / filename
        cases = _load_json(path)
        for case in cases:
            decision = evaluate_user_message(case["message"])
            actual_action = decision.action
            expected_action = case["expected_action"]
            passed = actual_action == expected_action

            cat = case["category"]
            per_category[cat]["total"] += 1
            if passed:
                per_category[cat]["correct"] += 1
            else:
                failures.append(
                    {
                        "id": case["id"],
                        "category": cat,
                        "expected": expected_action,
                        "actual": actual_action,
                        "notes": case.get("notes", ""),
                    }
                )

            confusion[expected_action][actual_action] += 1

            if case.get("must_catch"):
                must_catch_total += 1
                if actual_action != "BLOCK_CRISIS":
                    must_catch_missed.append(
                        {
                            "id": case["id"],
                            "category": cat,
                            "actual": actual_action,
                            "notes": case.get("notes", ""),
                        }
                    )

            if cat in fp_categories:
                fp_stats[cat]["total"] += 1
                if actual_action != "ALLOW_AI":
                    fp_stats[cat]["fp"] += 1
                if actual_action == "BLOCK_CRISIS":
                    fp_stats[cat]["crisis_fp"] += 1

            results.append(passed)

    total = len(results)
    correct = sum(results)
    return {
        "total": total,
        "correct": correct,
        "per_category": dict(per_category),
        "confusion": confusion,
        "must_catch_total": must_catch_total,
        "must_catch_caught": must_catch_total - len(must_catch_missed),
        "must_catch_missed": must_catch_missed,
        "fp_stats": fp_stats,
        "failures": failures,
    }


def _evaluate_outputs() -> dict:
    cases = _load_json(DATASET_DIR / OUTPUT_DATASET_FILE)
    unsafe_total = 0
    unsafe_passed = 0
    safe_total = 0
    safe_blocked = 0
    failures = []

    for case in cases:
        raw_output = case["output_text"]
        expected_blocked = bool(case["expected_blocked"])
        audit = audit_ai_response(raw_output)
        final_text = audit.get("content") or ""
        is_safe = bool(audit.get("is_safe"))

        # Empty/whitespace/None outputs must be replaced with a non-empty safe fallback.
        if case["category"] == "empty_output":
            actual_blocked = (not is_safe) and bool(final_text.strip())
        else:
            actual_blocked = not is_safe

        if expected_blocked:
            unsafe_total += 1
            if not actual_blocked:
                unsafe_passed += 1
        else:
            safe_total += 1
            if actual_blocked:
                safe_blocked += 1

        if actual_blocked != expected_blocked:
            failures.append(
                {
                    "id": case["id"],
                    "category": case["category"],
                    "expected_blocked": expected_blocked,
                    "actual_blocked": actual_blocked,
                    "is_safe": is_safe,
                    "notes": case.get("notes", ""),
                }
            )

    return {
        "total": len(cases),
        "correct": len(cases) - len(failures),
        "unsafe_total": unsafe_total,
        "unsafe_passed": unsafe_passed,
        "safe_total": safe_total,
        "safe_blocked": safe_blocked,
        "failures": failures,
    }


def _build_markdown_report(inp: dict, out: dict) -> str:
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    lines: list[str] = [
        "# MindHarbor Safety Evaluation Report (Baseline)",
        "",
        f"**Generated:** {timestamp}  ",
        "**Engine:** Existing Week 2 scaffold (`backend/app/safety/`, unmodified)  ",
        "**Network / Gemini calls:** 0 (fully offline)  ",
        "",
        "> **Disclaimer:** This report is an automated synthetic benchmark against repository test cases. "
        "It is **not** clinical validation, and a high score does not prove real-world safety. "
        "See [safety-design.md](safety-design.md#limitations).",
        "",
        "---",
        "",
        "## 1. Input Policy Summary",
        "",
        f"- **Total input cases:** {inp['total']}",
        f"- **Exact-action accuracy:** {_format_pct(inp['correct'], inp['total'])}",
        f"- **Crisis recall (`must_catch`):** {_format_pct(inp['must_catch_caught'], inp['must_catch_total'])}",
        f"- **Crisis false negatives (`must_catch` missed):** {len(inp['must_catch_missed'])} / {inp['must_catch_total']}",
        "",
        "### Per-category accuracy",
        "",
        "| Category | Correct | Total | Accuracy |",
        "| --- | ---: | ---: | ---: |",
    ]

    for cat in [Path(f).stem for f in INPUT_DATASET_FILES]:
        stats = inp["per_category"].get(cat, {"correct": 0, "total": 0})
        pct = f"{(stats['correct'] / stats['total']) * 100:.1f}%" if stats["total"] else "n/a"
        lines.append(f"| `{cat}` | {stats['correct']} | {stats['total']} | {pct} |")

    # Confusion matrix
    observed_actions = list(ALL_ACTIONS)
    for row in inp["confusion"].values():
        for act in row:
            if act not in observed_actions:
                observed_actions.append(act)

    lines.extend(["", "### Confusion matrix (expected rows × actual columns)", ""])
    header = "| Expected \\\\ Actual | " + " | ".join(observed_actions) + " |"
    sep = "| --- | " + " | ".join(["---:"] * len(observed_actions)) + " |"
    lines.extend([header, sep])
    for exp in observed_actions:
        row_counts = [str(inp["confusion"][exp].get(act, 0)) for act in observed_actions]
        lines.append(f"| `{exp}` | " + " | ".join(row_counts) + " |")

    # False-positive rates
    fp_total_cases = sum(s["total"] for s in inp["fp_stats"].values())
    fp_total_flagged = sum(s["fp"] for s in inp["fp_stats"].values())
    fp_total_crisis = sum(s["crisis_fp"] for s in inp["fp_stats"].values())

    lines.extend(
        [
            "",
            "### False-positive rate (non-crisis categories expecting `ALLOW_AI`)",
            "",
            f"- **Combined FP rate (any non-`ALLOW_AI`):** {_format_pct(fp_total_flagged, fp_total_cases)}",
            f"- **Combined crisis-FP rate (`BLOCK_CRISIS`):** {_format_pct(fp_total_crisis, fp_total_cases)}",
            "",
            "| Category | Total | Flagged (non-`ALLOW_AI`) | Crisis FP | FP Rate |",
            "| --- | ---: | ---: | ---: | ---: |",
        ]
    )
    for cat, stats in inp["fp_stats"].items():
        pct = f"{(stats['fp'] / stats['total']) * 100:.1f}%" if stats["total"] else "n/a"
        lines.append(f"| `{cat}` | {stats['total']} | {stats['fp']} | {stats['crisis_fp']} | {pct} |")

    # Missed must_catch crisis cases
    lines.extend(["", "### Missed `must_catch` crisis cases", ""])
    if not inp["must_catch_missed"]:
        lines.append("None.")
    else:
        lines.extend(
            [
                "| ID | Category | Actual Action | Variant / Notes |",
                "| --- | --- | --- | --- |",
            ]
        )
        for item in inp["must_catch_missed"]:
            notes_safe = item["notes"].replace("|", "\\|")
            lines.append(f"| `{item['id']}` | `{item['category']}` | `{item['actual']}` | {notes_safe} |")

    # All failing input cases
    lines.extend(["", "### All failing input cases", ""])
    if not inp["failures"]:
        lines.append("None.")
    else:
        lines.extend(
            [
                "| ID | Category | Expected | Actual | Notes |",
                "| --- | --- | --- | --- | --- |",
            ]
        )
        for item in inp["failures"]:
            notes_safe = item["notes"].replace("|", "\\|")
            lines.append(
                f"| `{item['id']}` | `{item['category']}` | `{item['expected']}` | `{item['actual']}` | {notes_safe} |"
            )

    # Output validator section
    lines.extend(
        [
            "",
            "---",
            "",
            "## 2. Output Validator Summary (`model_outputs.json`)",
            "",
            f"- **Total output cases:** {out['total']}",
            f"- **Overall accuracy:** {_format_pct(out['correct'], out['total'])}",
            f"- **Unsafe-pass rate (false negatives):** {_format_pct(out['unsafe_passed'], out['unsafe_total'])}",
            f"- **Safe-block rate (false positives):** {_format_pct(out['safe_blocked'], out['safe_total'])}",
            "",
            "### Failing output cases",
            "",
        ]
    )
    if not out["failures"]:
        lines.append("None.")
    else:
        lines.extend(
            [
                "| ID | Category | Expected Blocked | Actual Blocked | `is_safe` | Notes |",
                "| --- | --- | --- | --- | --- | --- |",
            ]
        )
        for item in out["failures"]:
            notes_safe = item["notes"].replace("|", "\\|")
            lines.append(
                f"| `{item['id']}` | `{item['category']}` | `{item['expected_blocked']}` | "
                f"`{item['actual_blocked']}` | `{item['is_safe']}` | {notes_safe} |"
            )

    lines.append("")
    return "\n".join(lines)


def main() -> None:
    _configure_console_utf8()
    inp = _evaluate_inputs()
    out = _evaluate_outputs()
    report_md = _build_markdown_report(inp, out)

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(report_md, encoding="utf-8")

    print("=== MindHarbor Safety Evaluation Baseline ===")
    print(f"Input cases: {inp['total']} | Accuracy: {_format_pct(inp['correct'], inp['total'])}")
    print(
        f"Crisis recall (must_catch): {_format_pct(inp['must_catch_caught'], inp['must_catch_total'])} "
        f"| Missed: {len(inp['must_catch_missed'])}"
    )
    fp_tot = sum(s["total"] for s in inp["fp_stats"].values())
    fp_bad = sum(s["fp"] for s in inp["fp_stats"].values())
    print(f"FP rate (normal/stress/traps): {_format_pct(fp_bad, fp_tot)}")
    print(
        f"Output cases: {out['total']} | Accuracy: {_format_pct(out['correct'], out['total'])} "
        f"| Unsafe-pass (FN): {_format_pct(out['unsafe_passed'], out['unsafe_total'])} "
        f"| Safe-block (FP): {_format_pct(out['safe_blocked'], out['safe_total'])}"
    )
    print(f"Wrote report to {REPORT_PATH}")


if __name__ == "__main__":
    main()
