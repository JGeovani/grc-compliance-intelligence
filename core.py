"""Backend local do MVP. Dados e descrições são exclusivamente didáticos."""
import sqlite3
import os
from contextlib import contextmanager
from pathlib import Path
from datetime import date, timedelta
import pandas as pd
from input_validation import validate_row
from sql_queries import READ_QUERIES, WRITE_QUERIES
import audit_trail

DB = Path(os.environ.get('GRC_DB_PATH', Path(__file__).parent / 'data' / 'grc.db'))
SCHEMA = '''
CREATE TABLE IF NOT EXISTS controls(id TEXT PRIMARY KEY, theme TEXT NOT NULL, description TEXT NOT NULL, applicable INTEGER NOT NULL CHECK(applicable IN (0,1)), justification TEXT NOT NULL CHECK(length(trim(justification))>0), implemented TEXT NOT NULL CHECK(implemented IN ('Sim','Parcial','Não')), assessment TEXT NOT NULL CHECK(assessment IN ('Conforme','Parcial','Não conforme','Não avaliado')), owner TEXT NOT NULL, CHECK(applicable=1 OR assessment='Não avaliado'));
CREATE TABLE IF NOT EXISTS requirements(id TEXT PRIMARY KEY, description TEXT NOT NULL, assessment TEXT NOT NULL CHECK(assessment IN ('Conforme','Parcial','Não conforme','Não avaliado')), owner TEXT NOT NULL, notes TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS risks(id TEXT PRIMARY KEY, description TEXT NOT NULL, asset TEXT NOT NULL, probability INTEGER NOT NULL CHECK(probability BETWEEN 1 AND 5), impact INTEGER NOT NULL CHECK(impact BETWEEN 1 AND 5), residual_p INTEGER NOT NULL CHECK(residual_p BETWEEN 1 AND 5), residual_i INTEGER NOT NULL CHECK(residual_i BETWEEN 1 AND 5), treatment TEXT NOT NULL CHECK(treatment IN ('Mitigar','Evitar','Transferir','Aceitar')), status TEXT NOT NULL CHECK(status IN ('Aberto','Em tratamento','Tratado','Aceito')), control_id TEXT REFERENCES controls(id), owner TEXT NOT NULL, CHECK(status!='Aceito' OR treatment='Aceitar'));
CREATE TABLE IF NOT EXISTS documents(id TEXT PRIMARY KEY, title TEXT NOT NULL, version TEXT NOT NULL, owner TEXT NOT NULL, review_due TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('Aprovado','Em revisão','Rascunho')));
CREATE TABLE IF NOT EXISTS evidence(id TEXT PRIMARY KEY, control_id TEXT NOT NULL REFERENCES controls(id), title TEXT NOT NULL, reference TEXT NOT NULL, collected TEXT NOT NULL, valid_until TEXT NOT NULL, owner TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('Pendente','Validada','Rejeitada')), CHECK(valid_until>=collected));
CREATE TABLE IF NOT EXISTS actions(id TEXT PRIMARY KEY, control_id TEXT REFERENCES controls(id), risk_id TEXT REFERENCES risks(id), finding TEXT NOT NULL, action TEXT NOT NULL, owner TEXT NOT NULL, due TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('Aberta','Em andamento','Concluída')), verification TEXT NOT NULL, CHECK(control_id IS NOT NULL OR risk_id IS NOT NULL), CHECK(status!='Concluída' OR length(trim(verification))>0));
CREATE TABLE IF NOT EXISTS awareness(id TEXT PRIMARY KEY, campaign TEXT NOT NULL, audience TEXT NOT NULL, target INTEGER NOT NULL CHECK(target>0), completed INTEGER NOT NULL CHECK(completed>=0 AND completed<=target), due TEXT NOT NULL, owner TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS changes(id INTEGER PRIMARY KEY AUTOINCREMENT, changed_at TEXT DEFAULT CURRENT_TIMESTAMP, entity TEXT NOT NULL, record_id TEXT NOT NULL, operation TEXT NOT NULL, old_data TEXT, new_data TEXT);
'''
TABLES = ['controls','requirements','risks','documents','evidence','actions','awareness']

@contextmanager
def connect(path=DB):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(path)
    try:
        c.execute('PRAGMA foreign_keys=ON')
        with c:
            yield c
    finally:
        c.close()

def init(path=DB, today=None):
    today=today or date.today()
    d=lambda n:(today+timedelta(days=n)).isoformat()
    with connect(path) as c:
        c.executescript(SCHEMA)
        c.execute('BEGIN IMMEDIATE')
        if 'actor' not in [r[1] for r in c.execute('PRAGMA table_info(changes)')]:
            c.execute('ALTER TABLE changes ADD COLUMN actor TEXT')
        if c.execute('SELECT count(*) FROM controls').fetchone()[0]: return
        controls=[
        ('A.5.1','Organizacional','Diretrizes de segurança','Política interna necessária','Sim','Conforme','GRC'),
        ('A.5.9','Organizacional','Cadastro de ativos','Ativos digitais no escopo','Parcial','Parcial','TI'),
        ('A.5.18','Organizacional','Revisão de permissões','Acessos a sistemas internos','Parcial','Não conforme','IAM'),
        ('A.5.24','Organizacional','Preparação para incidentes','Operação de serviços digitais','Sim','Conforme','SOC'),
        ('A.6.3','Pessoas','Treinamento de segurança','Equipe com acesso a informações','Parcial','Parcial','RH'),
        ('A.6.7','Pessoas','Proteção no trabalho remoto','Equipe distribuída','Sim','Conforme','TI'),
        ('A.7.4','Físico','Monitoramento de instalações','Sem instalação própria no escopo simulado; controles do fornecedor avaliados separadamente','Não','Não avaliado','GRC'),
        ('A.8.2','Tecnológico','Permissões privilegiadas','Administração de sistemas','Sim','Conforme','IAM'),
        ('A.8.8','Tecnológico','Tratamento de vulnerabilidades','Sistemas e serviços expostos','Parcial','Não conforme','SOC'),
        ('A.8.13','Tecnológico','Recuperação de dados','Continuidade de serviços','Sim','Conforme','TI'),
        ('A.8.15','Tecnológico','Registro de eventos','Rastreabilidade operacional','Sim','Conforme','SOC'),
        ('A.8.16','Tecnológico','Acompanhamento de eventos','Detecção de anomalias','Não','Não avaliado','SOC')]
        c.executemany('INSERT INTO controls VALUES (?,?,?,?,?,?,?,?)',[(i,t,s,int(i!='A.7.4'),j,m,a,o) for i,t,s,j,m,a,o in controls])
        c.executemany('INSERT INTO requirements VALUES (?,?,?,?,?)',[
          ('4','Contexto e escopo','Parcial','GRC','Revisar pertinência de questões climáticas (emenda 2024).'),('5','Direcionamento e responsabilidades','Conforme','Direção','Política aprovada no cenário.'),('6','Planejamento e tratamento de riscos','Parcial','GRC','Revisar riscos residuais e aprovações.'),('7','Recursos, comunicação e documentação','Parcial','RH','Treinamento pendente.'),('8','Execução operacional','Não avaliado','TI','Amostragem pendente.'),('9','Medição e avaliação do SGSI','Parcial','GRC','Preparar auditoria interna e análise crítica.'),('10','Correções e melhoria','Não conforme','GRC','Ação corretiva atrasada.')])
        c.executemany('INSERT INTO risks VALUES (?,?,?,?,?,?,?,?,?,?,?)',[
          ('R01','Acesso indevido após desligamento','Identidades',4,5,3,5,'Mitigar','Em tratamento','A.5.18','IAM'),('R02','Indisponibilidade por perda de dados','Backups',3,5,1,5,'Mitigar','Tratado','A.8.13','TI'),('R03','Exploração de falhas não corrigidas','Aplicações',5,5,4,5,'Mitigar','Aberto','A.8.8','SOC'),('R04','Engenharia social','Pessoas',4,4,2,4,'Mitigar','Em tratamento','A.6.3','RH')])
        c.executemany('INSERT INTO documents VALUES (?,?,?,?,?,?)', [('D01','Política de segurança','1.2','GRC',d(60),'Aprovado'),('D02','Procedimento de revisão de acessos','1.0','IAM',d(-12),'Em revisão'),('D03','Plano de resposta a incidentes','2.0','SOC',d(35),'Aprovado')])
        c.executemany('INSERT INTO evidence VALUES (?,?,?,?,?,?,?,?)', [('E01','A.5.1','Aprovação da política','SIM://politica/1.2',d(-20),d(60),'GRC','Validada'),('E02','A.5.18','Amostra de revisão de acessos','SIM://iam/revisao',d(-40),d(-5),'IAM','Validada'),('E03','A.8.13','Teste de restauração','SIM://backup/teste',d(-7),d(30),'TI','Validada'),('E04','A.6.3','Lista de participação','SIM://rh/treinamento',d(-4),d(20),'RH','Pendente'),('E05','A.8.8','Relatório de correções','SIM://soc/vuln',d(-2),d(20),'SOC','Rejeitada'),('E06','A.5.24','Exercício de resposta','SIM://soc/exercicio',d(-7),d(50),'SOC','Validada'),('E07','A.6.7','Checklist remoto','SIM://ti/remoto',d(-10),d(50),'TI','Validada'),('E08','A.8.2','Revisão de administradores','SIM://iam/admin',d(-10),d(50),'IAM','Validada'),('E09','A.8.15','Amostra de registros','SIM://soc/logs',d(-10),d(50),'SOC','Validada')])
        c.executemany('INSERT INTO actions VALUES (?,?,?,?,?,?,?,?,?)', [('AC01','A.5.18','R01','Revisão de acessos vencida','Revisar contas e obter aprovação','IAM',d(-7),'Em andamento',''),('AC02','A.8.8','R03','Correções críticas pendentes','Priorizar correções e validar reteste','SOC',d(7),'Aberta',''),('AC03','A.6.3','R04','Participação incompleta','Realizar campanha complementar','RH',d(15),'Aberta',''),('AC04','A.8.13','R02','Teste de restauração necessário','Executar teste de recuperação','TI',d(-3),'Concluída','E03: recuperação simulada validada')])
        c.executemany('INSERT INTO awareness VALUES (?,?,?,?,?,?,?)',[('T01','Phishing e engenharia social','Operação',40,32,d(15),'RH'),('T02','Boas práticas de acesso','TI',20,20,d(-2),'IAM')])

def read(table,path=DB):
    if table not in TABLES+['changes']: raise ValueError('Tabela inválida')
    with connect(path) as c: return pd.read_sql_query(READ_QUERIES[table],c)

def save(table, row, path=DB, *, actor=None, audit_required=False, audit_key_file=None):
    """Return True for a committed change, False for a validated no-op."""
    import json
    if table not in TABLES: raise ValueError('Tabela inválida')
    with connect(path) as c:
        c.execute('BEGIN IMMEDIATE')
        c.row_factory=sqlite3.Row
        prepared = audit_trail.prepare_write(c, required=audit_required, key_file=audit_key_file)
        cols, select_query, upsert_query = WRITE_QUERIES[table]
        row=validate_row(table,row,cols)
        old=c.execute(select_query,(row['id'],)).fetchone()
        if table=='evidence' and row['status']=='Validada' and row['collected']>date.today().isoformat(): raise ValueError('Evidência futura não pode ser validada')
        if prepared is not None and (not isinstance(actor, str) or not actor.strip()):
            raise audit_trail.AuditIntegrityError('Protected changes require an actor.')
        # Compare normalized values under the same write lock, after integrity and input checks.
        if old is not None and dict(old) == row:
            return False
        c.execute(upsert_query,[row[k] for k in cols])
        cursor = c.execute('INSERT INTO changes(entity,record_id,operation,old_data,new_data,actor) VALUES (?,?,?,?,?,?)',(table,row['id'],'UPDATE' if old else 'INSERT',json.dumps(dict(old),ensure_ascii=False) if old else None,json.dumps(row,ensure_ascii=False),actor))
        audit_trail.append(c, prepared, cursor.lastrowid)
    return True

def snapshot(path=DB):
    # Uma transação de leitura garante consistência entre as tabelas.
    with connect(path) as c:
        c.execute('BEGIN')
        return {t:pd.read_sql_query(READ_QUERIES[t], c) for t in TABLES}

def metrics(s,today=None):
    now=(today or date.today()).isoformat(); c=s['controls']; a=c[c.applicable==1]; e=s['evidence']; act=s['actions']; r=s['risks']; w=s['awareness']; docs=s['documents']; req=s['requirements']; req=req[req.id.isin(['4','5','6','7','8','9','10'])]
    valid=e[(e.status=='Validada') & (e.valid_until>=now) & (e.collected<=now)]
    pct=lambda n,d:round(100*n/d,1) if d else None
    return dict(compliance=pct((a.assessment=='Conforme').sum(),len(a)), coverage=pct((a.assessment!='Não avaliado').sum(),len(a)), evidence=pct(a.id.isin(valid.control_id).sum(),len(a)), overdue=int(((act.status!='Concluída')&(act.due<now)).sum()), critical=int(((r.residual_p*r.residual_i>=15)&(~r.status.isin(['Aceito','Tratado']))).sum()), training=pct(w.completed.sum(),w.target.sum()), docs_overdue=int((docs.review_due<now).sum()), req_compliance=pct((req.assessment=='Conforme').sum(),len(req)))

def alerts(s,today=None):
    now=(today or date.today()).isoformat(); out=[]; e=s['evidence']; c=s['controls']; a=s['actions']; r=s['risks']; d=s['documents']; w=s['awareness']
    valid=e[(e.status=='Validada')&(e.valid_until>=now)&(e.collected<=now)]
    for row in c[(c.applicable==1)&(c.assessment=='Conforme')&(~c.id.isin(valid.control_id))].itertuples(): out.append(('Alta',row.id,'Controle marcado conforme sem evidência válida cadastrada.'))
    for row in e[(e.valid_until<now)|(e.status=='Rejeitada')].itertuples(): out.append(('Alta',row.id,'Evidência vencida ou rejeitada; revisar suficiência.'))
    for row in a[(a.due<now)&(a.status!='Concluída')].itertuples(): out.append(('Alta',row.id,'Plano de ação atrasado.'))
    for row in r[(r.residual_p*r.residual_i>=15)].itertuples(): out.append(('Alta',row.id,'Risco residual alto/crítico (≥15); revisar tratamento ou aceite formal.'))
    for row in d[d.review_due<now].itertuples(): out.append(('Média',row.id,'Revisão documental vencida.'))
    for row in w[(w.completed<w.target)&(w.due<now)].itertuples(): out.append(('Média',row.id,'Treinamento incompleto após prazo.'))
    for row in c[(c.applicable==1)&(c.assessment=='Conforme')&(c.implemented!='Sim')].itertuples(): out.append(('Alta',row.id,'Avaliação conforme diverge da situação de implementação.'))
    return pd.DataFrame(out,columns=['Prioridade','Registro','Alerta'])
