"""
pipeline.py
-----------
Top-level orchestration: given raw FNOL text, runs the full agent pipeline
and returns the final JSON output exactly matching the required schema:

{
  "extractedFields": {},
  "missingFields": [],
  "recommendedRoute": "",
  "reasoning": ""
}

This is the single function the UI (or CLI) should call.
"""

import json
from extractor import extract_fields
from router import find_missing_fields, determine_route
from excel_logger import log_claim, check_duplicate_claim


def run_fnol_agent(document_text: str, log_to_excel: bool = True) -> dict:
    """Runs the full pipeline on a single FNOL document's raw text."""

    # Step 1: Extract fields (LLM primary, regex fallback -- see extractor.py)
    schema_result, method_used = extract_fields(document_text)
    flat_fields = schema_result.flatten()
    filled = sum(
        1 for value in flat_fields.values()
        if value not in [None, ""]
    )

    confidence = round((filled / len(flat_fields)) * 100, 2)

    if method_used == "regex_fallback":
        confidence -= 10

    confidence = max(confidence, 0)
    duplicate = check_duplicate_claim(
    flat_fields.get("policy_number"))
    filled = sum(
    1 for value in flat_fields.values()
    if value not in [None, ""]
    )

    confidence = round(
        (filled / len(flat_fields)) * 100,
        2
    )

    if method_used == "regex_fallback":
        confidence -= 10

    confidence = max(confidence, 0)

    # Step 2: Detect missing mandatory fields (pure Python, deterministic)
    missing = find_missing_fields(flat_fields)

    # Step 3: Determine route + reasoning (pure Python, deterministic -- see router.py)
    route, reasoning = determine_route(flat_fields, missing)

    # Step 4: Assemble final output in the exact required shape
    filled = sum(
    1 for value in flat_fields.values()
    if value not in [None, ""]
)

    confidence = round((filled / len(flat_fields)) * 100, 2)

    output = {
        "extractedFields": flat_fields,
        "missingFields": missing,
        "recommendedRoute": route,
        "reasoning": reasoning,
        "confidence": confidence,
        "_extractionMethod": method_used,
    }

    # Step 5: Log to Excel (upsert by policy number). Wrapped in try/except so
    # a logging failure (locked file, disk full, etc.) never breaks the agent
    # -- the JSON result is always returned regardless of logging outcome.
    if log_to_excel:
        try:
            log_status = log_claim(output)
            output["_excelLogStatus"] = log_status  # "appended" or "updated"
        except Exception as e:
            print(f"[pipeline] Excel logging failed, continuing without it. Reason: {e}")
            output["_excelLogStatus"] = "failed"

    return output


def run_fnol_agent_from_file(file_path: str) -> dict:
    """Convenience wrapper: reads a .txt file and runs the pipeline on it."""
    with open(file_path, "r", encoding="utf-8") as f:
        text = f.read()
    return run_fnol_agent(text)


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("Usage: python pipeline.py <path_to_fnol_file.txt>")
        sys.exit(1)

    result = run_fnol_agent_from_file(sys.argv[1])
    print(json.dumps(result, indent=2, ensure_ascii=False))
