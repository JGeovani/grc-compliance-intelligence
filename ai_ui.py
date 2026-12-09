"""Interface de IA: sugestões em sessão, nunca atualizações automáticas do SGSI."""
import json
import streamlit as st
import ai_grc

def render():
    st.subheader("Assistente de GRC — análise de evidências")
    st.warning("Somente exemplos sintéticos do repositório. As sugestões não certificam conformidade nem modificam controles, riscos ou evidências.")
    evidence_id=st.selectbox("Evidência sintética",list(ai_grc.FIXTURES),
                            format_func=lambda k:f"{k} — {ai_grc.FIXTURES[k][1]}",key="ai_evidence")
    fixture=ai_grc.load_fixture(evidence_id)
    st.caption("Controle: "+fixture["control"]+" | SHA-256: "+fixture["sha256"])
    with st.expander("Inspecionar conteúdo enviado ao analisador"):
        st.code(fixture["source"],language="text")
    mode=st.radio("Modo de análise",["Regras (sem IA)","Híbrido (Ollama + regras)","LLM local (experimental)"],key="ai_mode")
    consent=False
    model=ai_grc.MODELS[0]
    if mode!="Regras (sem IA)":
        model=st.selectbox("Modelo local",ai_grc.MODELS,key="ai_model")
        st.caption("Endpoint fixo 127.0.0.1:11434; no servidor onde o Streamlit executa. Configure Ollama em modo local, sem serviços de nuvem. Limite de geração: 400 tokens no modo híbrido, 900 no experimental. Nenhum envio automático.")
        consent=st.checkbox("Autorizo enviar somente a amostra sintética acima ao Ollama local.",key="ai_consent_"+evidence_id+"_"+model)
    signature=(evidence_id,mode,model,fixture["sha256"])
    if st.session_state.get("ai_signature")!=signature:
        st.session_state.pop("ai_report",None)
    st.session_state["ai_signature"]=signature
    if st.button("Analisar evidência",disabled=mode!="Regras (sem IA)" and not consent,key="ai_run"):
        st.session_state.pop("ai_report",None)
        try:
            with st.spinner("Executando análise..."):
                st.session_state["ai_report"]=ai_grc.analyze(evidence_id,{"Regras (sem IA)":"rules","Híbrido (Ollama + regras)":"hybrid","LLM local (experimental)":"ollama"}[mode],model,consent=consent)
        except (ValueError,OSError,TimeoutError,ai_grc.http.client.HTTPException) as exc:
            st.error("Não foi possível validar a análise. Confira o serviço local e o modelo ou use o modo de regras. Nenhum registro do SGSI foi alterado. Código: "+getattr(exc,"code","LOCAL_OR_VALIDATION_ERROR"))
    report=st.session_state.get("ai_report")
    if report is None:
        return
    st.caption(f"Motor: {report['engine']} | Latência: {report['elapsed_ms']} ms")
    if report["usage"] is not None:
        st.caption("Tokens informados pelo modelo: "+json.dumps(report["usage"]))
    if report.get("fact_origin")=="rules":
        st.info("Modo híbrido: fatos e prioridades calculados por regras; o LLM apenas seleciona ações predefinidas. Revise a adequação das sugestões.")
    else:
        st.info("Trechos são verificados literalmente; interpretações e recomendações ainda podem estar incorretas.")
    for finding in report["result"]["findings"]:
        st.text("Prioridade sugerida: "+finding["priority"])
        st.text("Trecho: "+finding["excerpt"])
        st.text("Observação: "+finding["observation"])
        st.text("Recomendação: "+finding["recommendation"])
    if not report["result"]["findings"]:
        st.info("Nenhum achado produzido. Isso não comprova conformidade.")
    st.markdown("**Limitações**")
    for limitation in report["result"]["limitations"]:
        st.text(limitation)
    st.caption("Revisão: "+report["review"])
    with st.form("ai_human_review"):
        decision=st.radio("Decisão humana",["Aceitar sugestões","Rejeitar sugestões"],key="ai_decision")
        notes=st.text_area("Justificativa",max_chars=1000,key="ai_notes")
        submit=st.form_submit_button("Registrar revisão na sessão")
    if submit:
        try:
            st.session_state["ai_report"]=ai_grc.human_review(report,decision,notes)
            st.rerun()
        except ValueError as exc:
            st.error(str(exc))
    st.download_button("Exportar análise JSON",json.dumps(report,ensure_ascii=False,indent=2),
                       file_name="analise-"+evidence_id+".json",mime="application/json")
    st.caption("O relatório existe apenas na sessão até exportação; não altera o SQLite e não é evidência de auditoria.")
