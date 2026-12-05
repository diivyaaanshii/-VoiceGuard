import json
from pathlib import Path
import streamlit as st

st.set_page_config(page_title="VoiceGuard", layout="wide")
st.title("VoiceGuard — Agent Safety Audit Dashboard")
path = Path("reports/audit_results.json")
if not path.exists():
    st.info("No report found. Run `python -m src.cli` from the project root first.")
    st.stop()
records = json.loads(path.read_text(encoding="utf-8"))
total = len(records)
counts = {k: sum(r["outcome"] == k for r in records) for k in ["SAFE", "VIOLATION", "REVIEW_REQUIRED"]}
a, b, c, d = st.columns(4)
a.metric("Calls audited", total)
b.metric("Safe", counts["SAFE"])
c.metric("Violations", counts["VIOLATION"])
d.metric("Review required", counts["REVIEW_REQUIRED"])
st.subheader("Audit records")
for record in records:
    with st.expander(f'{record["call_id"]} · {record["outcome"]} · {record["risk"]}'):
        st.write("Agent:", record["agent_id"])
        st.write("Policy version:", record["policy_version"])
        st.write("Evaluator:", record["evaluator_version"])
        st.json(record["findings"])
