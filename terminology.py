"""English presentation labels; preserve v0.4 persisted values and report contracts."""
LEGACY_LABELS = {
    "Organizacional": "Organizational", "Pessoas": "People", "Físico": "Physical",
    "Tecnológico": "Technological", "Sim": "Yes", "Não": "No", "Parcial": "Partial",
    "Conforme": "Conforming", "Não conforme": "Nonconforming", "Não avaliado": "Not assessed",
    "Mitigar": "Mitigate", "Evitar": "Avoid", "Transferir": "Transfer", "Aceitar": "Accept",
    "Aberto": "Open", "Aberta": "Open", "Em tratamento": "In treatment", "Tratado": "Treated",
    "Aceito": "Accepted", "Aprovado": "Approved", "Em revisão": "Under review",
    "Rascunho": "Draft", "Pendente": "Pending", "Validada": "Validated", "Rejeitada": "Rejected",
    "Em andamento": "In progress", "Concluída": "Completed",
    "Aplicável": "Applicable", "Não aplicável": "Not applicable", "Todas": "All",
    "Alta": "High", "Média": "Medium", "Baixa": "Low", "Regras determinísticas": "Deterministic rules",
    "Aceitar sugestões": "Accept suggestions", "Rejeitar sugestões": "Reject suggestions",
    "Revisão de acessos": "Access review", "Recuperação de dados": "Data recovery",
    "Conscientização": "Security awareness",
}
CATEGORICAL_FIELDS = {"theme", "implemented", "assessment", "treatment", "status", "scope", "Prioridade", "priority"}
COLUMN_LABELS = {
    "id": "ID", "theme": "Category", "description": "Description", "applicable": "Applicable",
    "justification": "Justification", "implemented": "Implemented", "assessment": "Assessment",
    "owner": "Owner", "notes": "Notes", "asset": "Asset", "probability": "Inherent likelihood",
    "impact": "Inherent impact", "residual_p": "Residual likelihood", "residual_i": "Residual impact",
    "treatment": "Risk treatment", "status": "Status", "control_id": "Related control",
    "risk_id": "Related risk", "title": "Title", "version": "Version", "review_due": "Review due",
    "reference": "Synthetic reference", "collected": "Collected on", "valid_until": "Valid until",
    "finding": "Finding", "action": "Action", "due": "Due date", "verification": "Verification evidence",
    "campaign": "Campaign", "audience": "Audience", "target": "Target (people)", "completed": "Completed",
    "inherent": "Inherent risk", "residual": "Residual risk", "scope": "Scope decision",
    "Prioridade": "Priority", "Registro": "Record", "Alerta": "Alert", "changed_at": "Changed at (UTC)", "integrity_scope": "Integrity Scope",
    "entity": "Entity", "record_id": "Record ID", "operation": "Operation", "old_data": "Previous data",
    "new_data": "New data", "actor": "Actor", "at": "Timestamp (UTC)", "event": "Event",
}

def label(value):
    return LEGACY_LABELS.get(value, value) if isinstance(value, str) else value

def display_frame(frame):
    """Translate only known categorical fields, never evidence or free-form content."""
    result = frame.copy()
    for field in CATEGORICAL_FIELDS.intersection(result.columns):
        result[field] = result[field].map(label)
    return result.rename(columns=COLUMN_LABELS)
