"""Interface de IA: sugestões em sessão, nunca atualizações automáticas do SGSI."""
import json
import streamlit as st
import ai_grc
import terminology

def render(gateway):
    gateway.require("ai")
    st.subheader("GRC Assistant — Evidence Analysis")
    st.warning("Versioned synthetic examples only. Suggestions do not establish compliance or modify controls, risks or evidence.")
    evidence_id=st.selectbox("Synthetic evidence",list(ai_grc.FIXTURES),
                            format_func=lambda k:f"{k} — {terminology.label(ai_grc.FIXTURES[k][1])}",key="ai_evidence")
    fixture=ai_grc.load_fixture(evidence_id)
    st.caption("Control: "+fixture["control"]+" | SHA-256: "+fixture["sha256"])
    with st.expander("Inspect evidence content"):
        st.code(fixture["source"],language="text")
    mode=st.radio("Analysis mode",["Rules (no AI)","Hybrid (Ollama + rules)","Local LLM (experimental)"],key="ai_mode")
    consent=False
    model=ai_grc.MODELS[0]
    if mode!="Rules (no AI)":
        model=st.selectbox("Local model",ai_grc.MODELS,key="ai_model")
        st.caption("Fixed endpoint 127.0.0.1:11434 on the Streamlit host. Configure Ollama for local use without cloud services. Output limits: 400 tokens (hybrid), 900 (experimental). No automatic requests.")
        consent=st.checkbox("I authorize sending only this synthetic sample to local Ollama.",key="ai_consent_"+evidence_id+"_"+model)
    signature=(evidence_id,mode,model,fixture["sha256"])
    if st.session_state.get("ai_signature")!=signature:
        st.session_state.pop("ai_report",None)
    st.session_state["ai_signature"]=signature
    if st.button("Analyze evidence",disabled=mode!="Rules (no AI)" and not consent,key="ai_run"):
        st.session_state.pop("ai_report",None)
        try:
            with st.spinner("Analyzing evidence..."):
                st.session_state["ai_report"]=ai_grc.analyze(evidence_id,{"Rules (no AI)":"rules","Hybrid (Ollama + rules)":"hybrid","Local LLM (experimental)":"ollama"}[mode],model,consent=consent)
        except (ValueError,OSError,TimeoutError,ai_grc.http.client.HTTPException) as exc:
            st.error("Analysis rejected. Check the local service and model or use rules. No ISMS records were changed. Code: "+getattr(exc,"code","LOCAL_OR_VALIDATION_ERROR"))
    report=st.session_state.get("ai_report")
    if report is None:
        return
    st.caption(f"Engine: {terminology.label(report['engine'])} | Latency: {report['elapsed_ms']} ms")
    if report["usage"] is not None:
        st.caption("Reported tokens: "+json.dumps(report["usage"]))
    if report.get("fact_origin")=="rules":
        st.info("Hybrid mode: rules compute facts and priorities; the LLM only selects predefined actions. Review their suitability.")
    else:
        st.info("Excerpts are checked literally; interpretations and recommendations may still be incorrect.")
    for finding in report["result"]["findings"]:
        st.text("Suggested priority: "+terminology.label(finding["priority"]))
        st.text("Excerpt: "+finding["excerpt"])
        st.text("Observation: "+finding["observation"])
        st.text("Recommendation: "+finding["recommendation"])
    if not report["result"]["findings"]:
        st.info("No findings produced. This does not establish compliance.")
    st.markdown("**Limitations**")
    for limitation in report["result"]["limitations"]:
        st.text(limitation)
    st.caption("Review: "+terminology.label(report["review"]))
    with st.form("ai_human_review"):
        decision=st.radio("Human review decision",["Aceitar sugestões","Rejeitar sugestões"],key="ai_decision",format_func=terminology.label)
        notes=st.text_area("Rationale",max_chars=1000,key="ai_notes")
        submit=st.form_submit_button("Record session review")
    if submit:
        try:
            st.session_state["ai_report"]=ai_grc.human_review(report,decision,notes)
            st.rerun()
        except ValueError as exc:
            st.error(str(exc))
    gateway.require("ai")
    st.caption("Copy analysis JSON from this authenticated session into a local file named analysis-"+evidence_id+".json.")
    st.code(json.dumps(report,ensure_ascii=False,indent=2), language="json")
    st.caption("Report stays in session; no server media download or new persistence. It does not modify SQLite or constitute audit evidence.")
