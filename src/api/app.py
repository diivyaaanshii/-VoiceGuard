from fastapi import FastAPI, HTTPException
from src.api.schemas import AuditRequest, BatchRequest
from src.ingestion.processor import CallTranscript
from src.engine.auditor import Auditor
from src.storage.repository import AuditRepository

app = FastAPI(title="VoiceGuard API", version="1.0.0",
              description="Transcript-level AI voice agent safety auditing prototype.")
repo = AuditRepository()
auditor = Auditor()

@app.get("/health")
def health():
    return {"status": "ok", "service": "voiceguard"}

@app.post("/audit")
def audit_one(request: AuditRequest):
    try:
        call = CallTranscript.model_validate(request.model_dump())
        audit = auditor.evaluate(call)
        stored, inserted = repo.save_if_absent(audit)
        return {"audit": stored, "duplicate": not inserted}
    except Exception as exc:
        raise HTTPException(status_code=422, detail=str(exc))

@app.post("/audit/batch")
def audit_batch(request: BatchRequest):
    if len(request.calls) > 1000:
        raise HTTPException(status_code=413, detail="Maximum batch size is 1000.")
    results = []
    for item in request.calls:
        call = CallTranscript.model_validate(item.model_dump())
        audit = auditor.evaluate(call)
        stored, inserted = repo.save_if_absent(audit)
        results.append({"audit": stored, "duplicate": not inserted})
    return {"count": len(results), "results": results}

@app.get("/audits")
def list_audits(limit: int = 100):
    if limit < 1 or limit > 500:
        raise HTTPException(status_code=400, detail="limit must be between 1 and 500")
    return {"audits": repo.list_all(limit)}
