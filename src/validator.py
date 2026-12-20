import json
from pathlib import Path


def validate_records(
    json_path: str, output_path: str = "examples/validated_output.json"
) -> dict:
    data = json.loads(Path(json_path).read_text(encoding="utf-8"))
    approved = []
    review_queue = []

    for r in data:
        missing = []
        if not r.get("emails"):
            missing.append("emails")
        if not r.get("dates"):
            missing.append("dates")
        if not r.get("amounts"):
            missing.append("amounts")

        if missing:
            review_queue.append(
                {"record": r, "reason": f"Missing fields: {', '.join(missing)}"}
            )
        else:
            approved.append(r)

    result = {
        "total": len(data),
        "approved": len(approved),
        "in_review": len(review_queue),
        "records": approved,
        "review_queue": review_queue,
    }
    Path(output_path).write_text(
        json.dumps(result, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(
        f"Validation complete: {len(approved)} approved, {len(review_queue)} in review -> {output_path}"
    )
    return result


if __name__ == "__main__":
    validate_records("examples/sample_output.json")
