from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
import streamlit as st
from src.ingestion import load_transcripts
from src.audit import audit_conversations
from src.database import AuditStore
from src.policy_engine import policy_catalog
from src.ai_analyzer import AIAnalyzer

st.set_page_config(page_title="VoiceGuard AI", page_icon="🛡️", layout="wide")
st.title("🛡️ VoiceGuard AI")
st.caption("Explainable transcript safety auditing • deterministic rules + optional contextual AI")
st.info("This is a screening aid, not a guarantee of compliance or a substitute for human review.")

with st.sidebar:
    st.header("Audit controls")
    uploaded = st.file_uploader("Upload CSV or JSON transcripts", type=["csv", "json"])
    use_ai = st.checkbox("Enable optional AI contextual review", value=False,
                         help="Requires OPENAI_COMPATIBLE_ENDPOINT and OPENAI_API_KEY environment variables.")
    db_path = st.text_input("SQLite database", value="voiceguard.db")
    run = st.button("Run safety audit", type="primary", disabled=uploaded is None)

if run and uploaded:
    suffix = Path(uploaded.name).suffix.lower()
    temp_path = Path("uploaded_transcripts" + suffix)
    temp_path.write_bytes(uploaded.getvalue())
    try:
        turns = load_transcripts(temp_path)
        results = audit_conversations(turns, AIAnalyzer() if use_ai else None)
        store = AuditStore(db_path)
        inserted = sum(store.save(r) for r in results)
        st.success(f"Audited {len(results)} conversations; saved {inserted} new records.")
    except Exception as exc:
        st.error(f"Could not complete audit: {exc}")
    finally:
        temp_path.unlink(missing_ok=True)

try:
    rows = AuditStore(db_path).all()
except Exception:
    rows = []

if rows:
    df = pd.DataFrame(rows)
    total = len(rows)
    flagged = int((df["status"] == "flagged").sum())
    findings = [f for row in rows for f in row["findings"]]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Conversations audited", total)
    c2.metric("Flagged conversations", flagged)
    c3.metric("Findings", len(findings))
    c4.metric("Flag rate", f"{flagged/total*100:.1f}%" if total else "0%")
    st.subheader("Audit history")
    st.dataframe(df[["conversation_id", "status", "utterance_count", "created_at"]],
                 use_container_width=True, hide_index=True)
    st.subheader("Findings")
    if findings:
        fdf = pd.DataFrame(findings)
        severity = st.multiselect("Severity", ["critical", "high", "medium", "low"],
                                  default=["critical", "high", "medium", "low"])
        fdf = fdf[fdf["severity"].isin(severity)]
        st.dataframe(fdf[["rule_id", "category", "severity", "evidence", "explanation", "source"]],
                     use_container_width=True, hide_index=True)
        st.download_button("Download findings CSV", fdf.to_csv(index=False),
                           file_name="voiceguard_findings.csv", mime="text/csv")
    else:
        st.success("No findings in the stored audit records.")
else:
    st.write("Upload a transcript file and run an audit to populate this dashboard.")

with st.expander("Policy catalogue"):
    st.dataframe(pd.DataFrame(policy_catalog()), use_container_width=True, hide_index=True)
