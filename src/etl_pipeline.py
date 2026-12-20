import csv
import json
import re
from pathlib import Path


def extract(input_path: str) -> str:
    return Path(input_path).read_text(encoding="utf-8", errors="replace")


def clean(text: str) -> str:
    text = text.replace("\r\n", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def structure(clean_text: str) -> list[dict]:
    emails = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", clean_text)
    dates = re.findall(r"\b\d{2}/\d{2}/\d{4}\b", clean_text)
    times = re.findall(r"(?<!/)\b\d{4}\s*(?:Hs|hs)\b", clean_text)
    amounts = re.findall(r"\$\s?\d[\d,]*(?:\.\d{1,2})?", clean_text)
    lines = [ln.strip(" -•\t") for ln in clean_text.splitlines() if ln.strip()]

    return [
        {
            "total_lines": len(lines),
            "emails": sorted(set(emails)),
            "dates": dates,
            "times": [t.strip() for t in times],
            "amounts": amounts,
            "lines": lines,
        }
    ]


def export(records: list[dict], output_base: str = "examples/sample_output") -> None:
    Path(f"{output_base}.json").write_text(
        json.dumps(records, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    csv_rows = [
        {
            "total_lines": r["total_lines"],
            "emails": "; ".join(r["emails"]),
            "dates": "; ".join(r["dates"]),
            "times": "; ".join(r["times"]),
            "amounts": "; ".join(r["amounts"]),
        }
        for r in records
    ]
    with open(f"{output_base}.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["total_lines", "emails", "dates", "times", "amounts"]
        )
        writer.writeheader()
        writer.writerows(csv_rows)


def run_pipeline(input_path: str, output_base: str = "examples/sample_output") -> None:
    raw = extract(input_path)
    cleaned = clean(raw)
    data = structure(cleaned)
    export(data, output_base)
    print(f"Done: {output_base}.json and {output_base}.csv generated.")


if __name__ == "__main__":
    run_pipeline("examples/sample_raw_invoices.txt", "examples/sample_output")
