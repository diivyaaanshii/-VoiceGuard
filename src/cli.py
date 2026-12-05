import argparse, json
from pathlib import Path
from src.ingestion.processor import parse_call
from src.engine.auditor import Auditor
from src.storage.repository import AuditRepository

def main():
    parser = argparse.ArgumentParser(description="Audit a batch of voice-agent transcripts.")
    parser.add_argument("--input", default="data/sample_calls.json")
    parser.add_argument("--output", default="reports")
    parser.add_argument("--db", default="data/voiceguard.db")
    args = parser.parse_args()
    raw_calls = json.loads(Path(args.input).read_text(encoding="utf-8"))
    if not isinstance(raw_calls, list):
        raise SystemExit("Input JSON must be an array of call objects.")
    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)
    repo = AuditRepository(args.db)
    auditor = Auditor()
    results = []
    for raw in raw_calls:
        call = parse_call(raw)
        audit = auditor.evaluate(call)
        stored, inserted = repo.save_if_absent(audit)
        stored["duplicate"] = not inserted
        results.append(stored)
    summary = {
        "total_submitted": len(results),
        "new_records": sum(not x["duplicate"] for x in results),
        "duplicates": sum(x["duplicate"] for x in results),
        "outcomes": {k: sum(x["outcome"] == k for x in results) for k in ["SAFE", "VIOLATION", "REVIEW_REQUIRED"]},
        "risk_distribution": {k: sum(x["risk"] == k for x in results) for k in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]},
    }
    (out_dir / "audit_results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(f"\nReports written to: {out_dir.resolve()}")

if __name__ == "__main__":
    main()
