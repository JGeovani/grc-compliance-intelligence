import sqlite3
from datetime import date
import pandas as pd
import streamlit as st
import core
import reporting
import iso_catalog
import ai_ui
import auth_ui
import security
import terminology
import evidence_ui
import audit_trail
import audit_ui
from secure_store import Gateway

st.set_page_config(page_title='GRC Compliance Intelligence',page_icon='🛡️',layout='wide')
store,token,principal=auth_ui.gate()
gateway=Gateway(store,token,core.DB)
permissions=security.ROLES[principal['role']]
gateway.initialize()
st.title('GRC Compliance Intelligence')
st.caption('ISO/IEC 27001:2022 • Synthetic ISMS • Portfolio by Geovani dos Santos')
st.sidebar.warning('Educational environment. Do not enter real or confidential data.')
sections={'Dashboard':None,'Controls & SoA':'controls','Requirements Checklist':'requirements','ISO Coverage':None,'Risk Matrix':'risks','Documents & Policies':'documents','Evidence':'evidence','Secure Evidence Management':None,'Action Plans':'actions','Security Awareness':'awareness','Intelligence & Alerts':None,'GRC Assistant':None,'Audit Trail & Exports':None}
visible=[name for name in sections if (name!='Secure Evidence Management' or 'evidence_read' in permissions) and (name!='GRC Assistant' or 'ai' in permissions) and (name!='Audit Trail & Exports' or 'audit' in permissions)]
page=st.sidebar.radio('Modules',visible)
s=gateway.snapshot(); today=date.today().isoformat()
labels=terminology.COLUMN_LABELS
options={'theme':['Organizacional','Pessoas','Físico','Tecnológico'],'implemented':['Sim','Parcial','Não'],'assessment':['Conforme','Parcial','Não conforme','Não avaliado'],'treatment':['Mitigar','Evitar','Transferir','Aceitar']}
statuses={'risks':['Aberto','Em tratamento','Tratado','Aceito'],'documents':['Aprovado','Em revisão','Rascunho'],'evidence':['Pendente','Validada','Rejeitada'],'actions':['Aberta','Em andamento','Concluída']}
def show(df): st.dataframe(terminology.display_frame(df),hide_index=True,use_container_width=True)
def csv(df,name):
    if 'export' in permissions:
        st.download_button('Export CSV',gateway.csv(df),name+'.csv','text/csv',key='csv_'+name)
def pct(x): return 'N/A' if x is None else f'{x:.1f}%'
if page=='Dashboard':
    st.subheader('Executive Overview')
    st.info('Metrics cover recorded data only. ISO Coverage shows the full reference catalog and pending decisions. Legacy clause groups and detailed requirements have separate coverage. These educational indicators do not establish full compliance.')
    m=core.metrics(s)
    for cols, vals in [(st.columns(4), [('Conforming controls',pct(m['compliance'])),('Assessment coverage',pct(m['coverage'])),('Valid evidence coverage',pct(m['evidence'])),('Overdue actions',m['overdue'])]),(st.columns(4), [('Open high/critical risks',m['critical']),('Training completion',pct(m['training'])),('Overdue reviews',m['docs_overdue']),('Conforming legacy clause groups',pct(m['req_compliance']))])]:
        for col,(label,value) in zip(cols,vals): col.metric(label,value)
    a=s['controls'].query('applicable==1'); st.subheader('Applicable Control Status'); st.bar_chart(a.assessment.map(terminology.label).value_counts())
    st.subheader('Priority Findings'); show(core.alerts(s))
    st.caption('Compliance = conforming applicable controls / applicable controls; evidence coverage = applicable controls with at least one validated current evidence item / applicable controls. Training = completions / target. Open high/critical risks = residual score ≥15, not treated or accepted. Metrics do not replace audit judgment.')
elif page=='GRC Assistant':
    gateway.require('ai')
    ai_ui.render()
elif page=='Secure Evidence Management':
    gateway.require('evidence_read')
    evidence_ui.render(gateway,s,permissions)
elif page=='ISO Coverage':
    iso_catalog.render(s, gateway, permissions)
elif sections[page]:
    table=sections[page]; df=s[table]; st.subheader(page)
    if table=='controls': st.info('Educational Statement of Applicability (SoA): applicability, justification and implementation. See ISO Coverage for pending decisions. Assessment and implementation are distinct.')
    if table=='requirements': st.info('Legacy records and detailed assessments; see ISO Coverage for the reference checklist. Review the 2024 amendment in the organizational context.')
    if table=='risks':
        display=df.assign(inherent=df.probability*df.impact,residual=df.residual_p*df.residual_i)
        show(display); matrix=pd.crosstab(df.residual_p,df.residual_i).reindex(index=range(5,0,-1),columns=range(1,6),fill_value=0); st.caption('Residual risk matrix: rows = likelihood, columns = impact, cells = risk count. Illustrative 1–5 scale; priority threshold 15.'); st.dataframe(matrix)
    else: show(df)
    csv(df,table)
    if 'write' not in permissions:
        st.info('Read-only access.')
        st.stop()
    st.subheader('Create or Update Record')
    choice=st.selectbox('Record', ['New']+df.id.tolist(),key=table+'_choice')
    current={} if choice=='New' else df.loc[df.id==choice].iloc[0].to_dict()
    row={}
    with st.form(table+'_'+choice):
        for field in df.columns:
            label=labels.get(field,field); val=current.get(field)
            if field=='id': row[field]=st.text_input(label,value=str(val or ''),disabled=choice!='New')
            elif field=='applicable': row[field]=int(st.checkbox(label,value=bool(val) if val is not None else True))
            elif field in ('probability','impact','residual_p','residual_i','target','completed'):
                bounded=field in ('probability','impact','residual_p','residual_i'); minimum=1 if bounded or field=='target' else 0
                row[field]=int(st.number_input(label,min_value=minimum,max_value=5 if bounded else 100000,value=int(val) if val is not None else minimum,step=1))
            elif field in ('due','review_due','collected','valid_until'): row[field]=st.date_input(label,value=date.fromisoformat(val) if val else date.today()).isoformat()
            elif field in ('control_id','risk_id'):
                ref=s['controls' if field=='control_id' else 'risks'].id.tolist(); opts=([None]+ref) if table!='evidence' else ref
                row[field]=st.selectbox(label,opts,index=opts.index(val) if val in opts else 0,format_func=lambda x:x or 'Not linked')
            elif field in options or field=='status':
                opts=statuses[table] if field=='status' else options[field]; row[field]=st.selectbox(label,opts,index=opts.index(val) if val in opts else 0,format_func=terminology.label)
            else: row[field]=st.text_input(label,value=str(val or ''))
        submit=st.form_submit_button('Save record')
    if submit:
        try:
            if choice=='New' and row['id'] in df.id.tolist(): raise ValueError('ID already exists; select the record to update.')
            if gateway.save(table,row):
                st.rerun()
            else:
                st.info('No changes detected. No audit event created.')
        except (ValueError,sqlite3.Error,OSError,security.AccessDenied) as exc: st.error(f'Unable to save: {exc}')
elif page=='Intelligence & Alerts':
    st.subheader('Rule-based Triage')
    st.caption('Rules flag inconsistencies for human review; they do not establish compliance.')
    result=core.alerts(s); show(result); csv(result,'alerts')
    st.subheader('AI Prompt Preparation')
    st.info('This module prepares prompts; GRC Assistant provides optional local analysis.')
    prompt='Atue como assistente de GRC. Analise os alertas sintéticos abaixo; priorize pendências, explique incertezas e proponha próximos passos. Não invente evidências, não certifique conformidade e não altere registros. Separe fatos de hipóteses. Solicite revisão humana.\n\n'+result.to_csv(index=False)
    if 'ai' in permissions:
        gateway.require('ai')
        st.code(prompt,language='text')
    if 'export' in permissions:
        gateway.require('export')
        st.download_button('Download prompt',prompt,'grc_prompt.txt')
else:
    gateway.require('audit')
    st.subheader('Change History & Exports')
    st.caption('Legacy records are sealed as a baseline; new changes are authenticated. No independent non-repudiation or automatic external anchoring.')
    if st.button('Verify ISMS audit trail'):
        try:
            status=gateway.audit_status()
            st.success(f"Audit trail verified: {status['protected_events']} protected events, {status['legacy_count']} legacy records.")
            st.json(status)
        except (ValueError, OSError, sqlite3.Error, security.AccessDenied):
            st.error('Audit verification failed or enrollment missing. Stop writes and consult the local operator.')
    try:
        history=gateway.history()
        show(history)
        csv(history,'history')
        audit_ui.render_change_viewer(history)
    except (ValueError, OSError, sqlite3.Error, security.AccessDenied):
        st.warning('Verified history unavailable. Initialize or recover the audit trail using docs/AUDIT_INTEGRITY.md.')
    st.caption('External checkpoint creation and comparison are offline CLI operations; local verification alone cannot detect all rollback.')
    st.subheader('Authentication & Authorization Events')
    st.dataframe(audit_ui.authentication_display(gateway.events()),hide_index=True)
    for t in core.TABLES: st.download_button('Export '+t,gateway.csv(s[t]),t+'.csv','text/csv',key='export_'+t)

    st.subheader('ISMS Review Package')
    st.caption('Synthetic records with SHA-256 manifest. No original attachments or proof of audit.')
    st.download_button('Download review package (.zip)',gateway.pack(s),f'grc-review-{today}.zip','application/zip')
