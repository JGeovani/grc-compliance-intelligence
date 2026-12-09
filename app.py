import sqlite3
from datetime import date
import pandas as pd
import streamlit as st
import core
import reporting
import iso_catalog
import ai_ui

st.set_page_config(page_title='GRC Compliance Intelligence',page_icon='🛡️',layout='wide')
core.init(core.DB)
st.title('GRC Compliance Intelligence')
st.caption('ISO/IEC 27001:2022 • SGSI simulado • Portfólio de Geovani dos Santos')
st.sidebar.warning('Ambiente didático. Não inserir dados reais ou confidenciais.')
sections={'Dashboard':None,'Controles e SoA':'controls','Checklist de requisitos':'requirements','Cobertura ISO':None,'Matriz de riscos':'risks','Documentos e políticas':'documents','Evidências':'evidence','Planos de ação':'actions','Conscientização':'awareness','Inteligência e alertas':None,'Assistente de GRC':None,'Histórico e exportação':None}
page=st.sidebar.radio('Módulos',list(sections))
s=core.snapshot(core.DB); today=date.today().isoformat()
labels={'id':'ID','theme':'Categoria','description':'Descrição','applicable':'Aplicável','justification':'Justificativa','implemented':'Implementado','assessment':'Avaliação','owner':'Responsável','notes':'Observações','asset':'Ativo','probability':'Probabilidade inerente','impact':'Impacto inerente','residual_p':'Probabilidade residual','residual_i':'Impacto residual','treatment':'Tratamento','status':'Status','control_id':'Controle relacionado','risk_id':'Risco relacionado','title':'Título','version':'Versão','review_due':'Revisar até','reference':'Referência sintética','collected':'Coletada em','valid_until':'Validade','finding':'Achado / desvio','action':'Ação','due':'Prazo','verification':'Evidência de verificação','campaign':'Campanha','audience':'Público','target':'Meta (pessoas)','completed':'Concluíram'}
options={'theme':['Organizacional','Pessoas','Físico','Tecnológico'],'implemented':['Sim','Parcial','Não'],'assessment':['Conforme','Parcial','Não conforme','Não avaliado'],'treatment':['Mitigar','Evitar','Transferir','Aceitar']}
statuses={'risks':['Aberto','Em tratamento','Tratado','Aceito'],'documents':['Aprovado','Em revisão','Rascunho'],'evidence':['Pendente','Validada','Rejeitada'],'actions':['Aberta','Em andamento','Concluída']}
def show(df): st.dataframe(df.rename(columns=labels),hide_index=True,use_container_width=True)
def csv(df,name): st.download_button('Exportar CSV',reporting.safe_csv(df),name+'.csv','text/csv',key='csv_'+name)
def pct(x): return 'N/D' if x is None else f'{x:.1f}%'
if page=='Dashboard':
    st.subheader('Visão executiva')
    st.info('Indicadores dos registros cadastrados. Consulte Cobertura ISO para verificar o catálogo completo e as decisões pendentes. A métrica de macrotemas históricos usa somente as sete avaliações originais; os itens detalhados têm cobertura independente. Os indicadores representam somente o cenário didático, não a conformidade integral com a norma.')
    m=core.metrics(s)
    for cols, vals in [(st.columns(4), [('Controles conformes',pct(m['compliance'])),('Cobertura da avaliação',pct(m['coverage'])),('Cobertura de evidências válidas',pct(m['evidence'])),('Ações atrasadas',m['overdue'])]),(st.columns(4), [('Riscos altos/críticos em aberto',m['critical']),('Adesão a treinamento',pct(m['training'])),('Revisões vencidas',m['docs_overdue']),('Macrotemas históricos conformes',pct(m['req_compliance']))])]:
        for col,(label,value) in zip(cols,vals): col.metric(label,value)
    a=s['controls'].query('applicable==1'); st.subheader('Situação dos controles aplicáveis'); st.bar_chart(a.assessment.value_counts())
    st.subheader('Pendências prioritárias'); show(core.alerts(s))
    st.caption('Conformidade = controles aplicáveis avaliados como conformes / controles aplicáveis; evidências = controles aplicáveis com ao menos uma evidência validada e vigente / controles aplicáveis. Treinamento = conclusões / meta. Riscos em aberto = residuais ≥15 não tratados nem aceitos. Indicadores não substituem julgamento de auditoria.')
elif page=='Assistente de GRC':
    ai_ui.render()
elif page=='Cobertura ISO':
    iso_catalog.render(s, core.DB)
elif sections[page]:
    table=sections[page]; df=s[table]; st.subheader(page)
    if table=='controls': st.info('SoA didática: aplicabilidade, justificativa e situação de implementação. Consulte Cobertura ISO para decisões pendentes. A coluna de avaliação é distinta da implementação.')
    if table=='requirements': st.info('Registros históricos e avaliações detalhadas; consulte Cobertura ISO para o checklist de referência. A emenda de 2024 deve ser analisada no contexto organizacional.')
    if table=='risks':
        display=df.assign(inerente=df.probability*df.impact,residual=df.residual_p*df.residual_i)
        show(display); matrix=pd.crosstab(df.residual_p,df.residual_i).reindex(index=range(5,0,-1),columns=range(1,6),fill_value=0); st.caption('Matriz residual: linhas = probabilidade, colunas = impacto; células = quantidade de riscos. Escala didática 1–5, limiar de prioridade 15.'); st.dataframe(matrix)
    else: show(df)
    csv(df,table)
    st.subheader('Cadastrar ou atualizar registro')
    choice=st.selectbox('Registro', ['Novo']+df.id.tolist(),key=table+'_choice')
    current={} if choice=='Novo' else df.loc[df.id==choice].iloc[0].to_dict()
    row={}
    with st.form(table+'_'+choice):
        for field in df.columns:
            label=labels.get(field,field); val=current.get(field)
            if field=='id': row[field]=st.text_input(label,value=str(val or ''),disabled=choice!='Novo')
            elif field=='applicable': row[field]=int(st.checkbox(label,value=bool(val) if val is not None else True))
            elif field in ('probability','impact','residual_p','residual_i','target','completed'):
                bounded=field in ('probability','impact','residual_p','residual_i'); minimum=1 if bounded or field=='target' else 0
                row[field]=int(st.number_input(label,min_value=minimum,max_value=5 if bounded else 100000,value=int(val) if val is not None else minimum,step=1))
            elif field in ('due','review_due','collected','valid_until'): row[field]=st.date_input(label,value=date.fromisoformat(val) if val else date.today()).isoformat()
            elif field in ('control_id','risk_id'):
                ref=s['controls' if field=='control_id' else 'risks'].id.tolist(); opts=([None]+ref) if table!='evidence' else ref
                row[field]=st.selectbox(label,opts,index=opts.index(val) if val in opts else 0,format_func=lambda x:x or 'Não vinculado')
            elif field in options or field=='status':
                opts=statuses[table] if field=='status' else options[field]; row[field]=st.selectbox(label,opts,index=opts.index(val) if val in opts else 0)
            else: row[field]=st.text_input(label,value=str(val or ''))
        submit=st.form_submit_button('Salvar registro')
    if submit:
        try:
            if choice=='Novo' and row['id'] in df.id.tolist(): raise ValueError('ID já existe; selecione o registro para atualizar.')
            core.save(table,row,core.DB); st.success('Registro salvo.'); st.rerun()
        except (ValueError,sqlite3.IntegrityError) as exc: st.error(f'Não foi possível salvar: {exc}')
elif page=='Inteligência e alertas':
    st.subheader('Triagem automatizada por regras')
    st.caption('As regras sinalizam inconsistências para revisão humana; não classificam conformidade de forma definitiva.')
    result=core.alerts(s); show(result); csv(result,'alertas')
    st.subheader('Assistente de IA — preparação de prompt')
    st.info('Este MVP não chama modelos de IA. Gera um prompt com registros sintéticos para revisão em uma ferramenta externa, mediante aprovação humana.')
    prompt='Atue como assistente de GRC. Analise os alertas sintéticos abaixo; priorize pendências, explique incertezas e proponha próximos passos. Não invente evidências, não certifique conformidade e não altere registros. Separe fatos de hipóteses. Solicite revisão humana.\n\n'+result.to_csv(index=False)
    st.code(prompt,language='text'); st.download_button('Baixar prompt',prompt,'prompt_grc.txt')
else:
    st.subheader('Histórico de alterações e exportação'); st.caption('Trilha local de alterações efetuadas pelos formulários. Não é um log inviolável e não identifica usuários.')
    show(core.read('changes',core.DB)); csv(core.read('changes',core.DB),'historico')
    for t in core.TABLES: st.download_button('Exportar '+t,reporting.safe_csv(s[t]),t+'.csv','text/csv',key='export_'+t)

    st.subheader('Pacote de revisão do SGSI')
    st.caption('Exportação de registros sintéticos com manifesto SHA-256. Não contém anexos originais nem comprovação de auditoria.')
    st.download_button('Baixar pacote de revisão (.zip)',reporting.audit_pack(s),f'grc-revisao-{today}.zip','application/zip')
