"""Referências didáticas e visão de cobertura; não reproduz o texto normativo."""
import pandas as pd

_GROUPS = {
    5: ("Organizacional", [
        "Diretrizes corporativas de segurança","Atribuição de responsabilidades","Separação de atividades incompatíveis","Compromisso dos gestores","Interação com autoridades","Participação em comunidades especializadas","Acompanhamento do cenário de ameaças","Segurança ao conduzir projetos","Cadastro e titularidade de ativos","Regras de utilização de recursos","Devolução de recursos corporativos","Classificação de dados","Identificação visual da classificação","Compartilhamento seguro de informações","Regras para autorização de acesso","Ciclo de vida das identidades","Proteção de credenciais","Revisão de permissões","Riscos associados a fornecedores","Requisitos de segurança nos contratos","Dependências da cadeia tecnológica","Acompanhamento de serviços terceirizados","Proteção ao consumir serviços em nuvem","Preparação para incidentes","Triagem de eventos suspeitos","Atuação diante de incidentes","Aprendizado após incidentes","Preservação de vestígios","Proteção durante interrupções","Preparação tecnológica para continuidade","Obrigações externas e contratuais","Direitos sobre criações intelectuais","Preservação de registros","Tratamento de dados pessoais","Avaliação independente de segurança","Verificação de adesão às regras","Instruções operacionais registradas"]),
    6: ("Pessoas", [
        "Verificações antes da contratação","Obrigações do vínculo profissional","Capacitação e conscientização","Tratamento disciplinar","Deveres após mudança ou saída","Compromissos de sigilo","Proteção no trabalho remoto","Comunicação de ocorrências de segurança"]),
    7: ("Físico", [
        "Delimitação de áreas protegidas","Autorização de entrada física","Proteção de ambientes e salas","Vigilância de instalações","Proteção contra condições ambientais","Conduta em áreas restritas","Proteção de mesas e telas","Localização e proteção de equipamentos","Proteção de recursos fora da organização","Ciclo de vida de mídias","Disponibilidade de utilidades","Proteção do cabeamento","Manutenção de equipamentos","Descarte ou reutilização protegida"]),
    8: ("Tecnológico", [
        "Proteção dos dispositivos de usuários","Administração de privilégios","Limitação de acesso a dados","Proteção do código-fonte","Verificação segura de identidade","Planejamento de capacidade","Prevenção de código malicioso","Tratamento de falhas técnicas","Controle de configurações","Remoção de dados","Ocultação de dados sensíveis","Prevenção de vazamento","Cópias e recuperação de dados","Redundância da infraestrutura","Registro de eventos","Acompanhamento de atividades","Alinhamento de relógios","Uso de utilitários privilegiados","Instalação de software em produção","Proteção de redes","Segurança de serviços de rede","Separação de segmentos de rede","Controle de navegação web","Uso de criptografia","Segurança ao desenvolver sistemas","Critérios de segurança de aplicações","Princípios de arquitetura segura","Práticas de programação segura","Verificação de segurança antes da entrega","Acompanhamento de desenvolvimento contratado","Separação de ambientes tecnológicos","Controle de alterações","Proteção de dados de teste","Proteção dos sistemas durante verificações"])
}
CONTROLS = {f"A.{group}.{i}": (theme, description)
            for group, (theme, descriptions) in _GROUPS.items()
            for i, description in enumerate(descriptions, 1)}
REQUIREMENTS = {
    "4.1": "Analisar contexto interno e externo e registrar a pertinência de questões climáticas.",
    "4.2": "Identificar partes interessadas e expectativas pertinentes, inclusive requisitos climáticos quando aplicáveis.",
    "4.3": "Definir limites, interfaces e escopo do SGSI.",
    "4.4": "Estabelecer processos do SGSI e suas interações.",
    "5.1": "Demonstrar patrocínio e compromisso da direção.",
    "5.2": "Manter diretrizes de segurança aprovadas e comunicadas.",
    "5.3": "Definir papéis e atribuições de segurança.",
    "6.1.1": "Planejar respostas a riscos e oportunidades do SGSI.",
    "6.1.2": "Definir critérios e processo de avaliação de riscos de informação.",
    "6.1.3": "Planejar tratamento, justificativas da SoA e aprovações de risco.",
    "6.2": "Definir objetivos mensuráveis e responsáveis.",
    "6.3": "Planejar alterações no sistema de gestão.",
    "7.1": "Verificar disponibilidade de recursos.",
    "7.2": "Demonstrar competências necessárias.",
    "7.3": "Verificar conscientização das pessoas.",
    "7.4": "Definir comunicações relevantes e seus destinatários.",
    "7.5.1": "Identificar documentação necessária ao SGSI.",
    "7.5.2": "Verificar identificação, revisão e aprovação de documentos.",
    "7.5.3": "Controlar acesso, versões, retenção e proteção documental.",
    "8.1": "Acompanhar critérios e execução dos processos operacionais.",
    "8.2": "Reavaliar riscos em intervalos planejados ou mudanças relevantes.",
    "8.3": "Acompanhar a execução do tratamento de riscos.",
    "9.1": "Definir indicadores, métodos e avaliação de resultados.",
    "9.2.1": "Planejar verificações internas de conformidade e desempenho.",
    "9.2.2": "Manter programa de auditoria, critérios e imparcialidade.",
    "9.3.1": "Realizar análise crítica pela direção em intervalos planejados.",
    "9.3.2": "Consolidar informações para a análise crítica.",
    "9.3.3": "Registrar decisões e encaminhamentos da análise crítica.",
    "10.1": "Promover evolução contínua do SGSI.",
    "10.2": "Tratar desvios, causas, ações corretivas e sua efetividade."
}
# Os rótulos e perguntas são resumos autorais para aprendizagem.
# A avaliação formal exige consultar a edição licenciada da norma.

def control_view(snapshot):
    existing = {r["id"]: r for r in snapshot["controls"].to_dict("records")}
    rows = []
    for key, (theme, description) in CONTROLS.items():
        saved = existing.get(key)
        rows.append(dict(id=key, theme=theme, description=description,
                         scope=("Pendente" if saved is None else
                                "Aplicável" if saved["applicable"] else "Não aplicável"),
                         justification=saved["justification"] if saved else "",
                         implemented=saved["implemented"] if saved else "Não definido",
                         assessment=saved["assessment"] if saved else "Não avaliado",
                         owner=saved["owner"] if saved else ""))
    return pd.DataFrame(rows)

def requirement_view(snapshot):
    existing = {r["id"]: r for r in snapshot["requirements"].to_dict("records")}
    return pd.DataFrame([dict(id=key, description=description,
                              assessment=existing[key]["assessment"] if key in existing else "Não avaliado",
                              owner=existing[key]["owner"] if key in existing else "",
                              notes=existing[key]["notes"] if key in existing else "")
                         for key, description in REQUIREMENTS.items()])

def coverage(snapshot):
    c = control_view(snapshot)
    r = requirement_view(snapshot)
    return dict(controls_total=len(c), scope_decided=int((c.scope != "Pendente").sum()),
                controls_evaluated=int(((c.scope == "Aplicável") & (c.assessment != "Não avaliado")).sum()),
                requirements_total=len(r), requirements_evaluated=int((r.assessment != "Não avaliado").sum()))

def render(snapshot, gateway, permissions):
    import streamlit as st
    import core
    import reporting
    import sqlite3
    import terminology
    st.subheader("ISO 27001 Coverage — Catalog & Detailed Checklist")
    st.info("Original reference summaries and questions; not normative text or a formal audit. "
            "Unreviewed controls remain pending. "
            "Detailed clauses are independent of the seven legacy clause groups.")
    k = coverage(snapshot)
    for col, (label, value) in zip(st.columns(3), [
        ("Controls with scope decision", f"{k['scope_decided']}/{k['controls_total']}"),
        ("Applicable controls assessed", str(k["controls_evaluated"])),
        ("Detailed requirements assessed", f"{k['requirements_evaluated']}/{k['requirements_total']}")]):
        col.metric(label, value)
    mode = st.radio("View", ["Annex A", "Clauses 4–10"], horizontal=True)
    states = ["Não avaliado", "Conforme", "Parcial", "Não conforme"]
    if mode == "Annex A":
        df = control_view(snapshot)
        theme = st.selectbox("Filter category", ["Todas"] + [x[0] for x in _GROUPS.values()], format_func=terminology.label)
        filtered = df if theme == "Todas" else df[df.theme == theme]
        st.dataframe(terminology.display_frame(filtered), hide_index=True)
        if "export" in permissions:
            st.download_button("Export full catalog", gateway.csv(df), "catalogo-iso.csv", "text/csv")
        if "write" not in permissions:
            return
        key = st.selectbox("Control to review", filtered.id.tolist())
        row = df[df.id == key].iloc[0]
        with st.form("catalog_" + key):
            st.caption(row.description)
            scope_opts = ["Pendente", "Aplicável", "Não aplicável"]
            scope = st.selectbox("Applicability decision", scope_opts, index=scope_opts.index(row.scope), format_func=terminology.label)
            reason = st.text_area("Decision justification", value=row.justification)
            owner = st.text_input("Owner", value=row.owner)
            impl_opts = ["Não", "Parcial", "Sim"]
            impl = st.selectbox("Implementation", impl_opts, index=impl_opts.index(row.implemented) if row.implemented in impl_opts else 0, format_func=terminology.label)
            assessment = st.selectbox("Assessment", states, index=states.index(row.assessment), format_func=terminology.label)
            submitted = st.form_submit_button("Record decision")
        if submitted:
            try:
                if scope == "Pendente":
                    if row.scope != "Pendente":
                        raise ValueError("Existing decision: revise justification instead of removing history.")
                    st.info("No change; control remains pending.")
                else:
                    if scope == "Não aplicável" and (impl != "Não" or assessment != "Não avaliado"):
                        raise ValueError("Not applicable: select implementation No and assessment Not assessed.")
                    changed = gateway.save("controls", dict(id=key, theme=row.theme, description=row.description,
                              applicable=int(scope == "Aplicável"), justification=reason,
                              implemented=impl, assessment=assessment, owner=owner))
                    if changed:
                        st.rerun()
                    else:
                        st.info("No changes detected. No audit event created.")
            except (ValueError, sqlite3.Error, OSError, PermissionError) as exc:
                st.error(str(exc))
    else:
        df = requirement_view(snapshot)
        st.dataframe(terminology.display_frame(df), hide_index=True)
        if "export" in permissions:
            st.download_button("Export detailed checklist", gateway.csv(df), "checklist-iso.csv", "text/csv")
        if "write" not in permissions:
            return
        key = st.selectbox("Requirement to review", df.id.tolist())
        row = df[df.id == key].iloc[0]
        with st.form("req_" + key):
            st.caption(row.description)
            assessment = st.selectbox("Assessment", states, index=states.index(row.assessment), format_func=terminology.label)
            owner = st.text_input("Owner", value=row.owner)
            notes = st.text_area("Evidence, gaps and notes", value=row.notes)
            submitted = st.form_submit_button("Record assessment")
        if submitted:
            try:
                if assessment != "Não avaliado" and not notes.strip():
                    raise ValueError("Provide assessment rationale.")
                changed = gateway.save("requirements", dict(id=key, description=row.description,
                          assessment=assessment, owner=owner, notes=notes))
                if changed:
                    st.rerun()
                else:
                    st.info("No changes detected. No audit event created.")
            except (ValueError, sqlite3.Error, OSError, PermissionError) as exc:
                st.error(str(exc))
