"""CLI runner to execute the full NightOwl Intelligence pipeline and verify all checks."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from analytics.pipeline import run_full_pipeline


def main() -> int:
    res = run_full_pipeline(persist=True)
    print("=== VALIDATION CHECKS ===")
    all_ok = True
    for chk in res["validations"]:
        status = "PASS" if chk.passed else "FAIL"
        print(f"[{status}] {chk.name}: {chk.actual} (expected: {chk.expected})")
        if not chk.passed:
            all_ok = False

    print("\n=== ALL 12 VERIFIED CHALLENGE ANSWERS ===")
    for ans in res["challenge_answers"]:
        print(f"{ans['question_id']}: {ans['answer']}")

    print("\n=== DUCKDB SQL PARITY SUMMARY ===")
    for qname, qres in res["sql_results"].items():
        print(f"  {qname}: {len(qres['records'])} row(s) from {qres['sql_file']}")

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
