from src.storage.repository import AuditRepository
from src.engine.auditor import Auditor

def test_duplicate_call_id_is_idempotent(tmp_path, safe_call):
    repo = AuditRepository(tmp_path / "test.db")
    audit = Auditor().evaluate(safe_call)
    first, inserted1 = repo.save_if_absent(audit)
    second, inserted2 = repo.save_if_absent(audit)
    assert inserted1 is True
    assert inserted2 is False
    assert first["call_id"] == second["call_id"]
    assert len(repo.list_all()) == 1
