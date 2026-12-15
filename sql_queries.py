"""Fixed SQL statements for the application schema. No runtime identifier interpolation."""

READ_QUERIES = {
    "controls": "SELECT * FROM controls ORDER BY id",
    "requirements": "SELECT * FROM requirements ORDER BY id",
    "risks": "SELECT * FROM risks ORDER BY id",
    "documents": "SELECT * FROM documents ORDER BY id",
    "evidence": "SELECT * FROM evidence ORDER BY id",
    "actions": "SELECT * FROM actions ORDER BY id",
    "awareness": "SELECT * FROM awareness ORDER BY id",
    "changes": "SELECT * FROM changes ORDER BY id",
}

WRITE_QUERIES = {
    "controls": (
        ("id", "theme", "description", "applicable", "justification", "implemented", "assessment", "owner"),
        "SELECT * FROM controls WHERE id=?",
        "INSERT INTO controls (id, theme, description, applicable, justification, implemented, assessment, owner) VALUES (?, ?, ?, ?, ?, ?, ?, ?) "
        "ON CONFLICT(id) DO UPDATE SET "
        "theme=excluded.theme, description=excluded.description, applicable=excluded.applicable, justification=excluded.justification, implemented=excluded.implemented, assessment=excluded.assessment, owner=excluded.owner",
    ),
    "requirements": (
        ("id", "description", "assessment", "owner", "notes"),
        "SELECT * FROM requirements WHERE id=?",
        "INSERT INTO requirements (id, description, assessment, owner, notes) VALUES (?, ?, ?, ?, ?) "
        "ON CONFLICT(id) DO UPDATE SET "
        "description=excluded.description, assessment=excluded.assessment, owner=excluded.owner, notes=excluded.notes",
    ),
    "risks": (
        ("id", "description", "asset", "probability", "impact", "residual_p", "residual_i", "treatment", "status", "control_id", "owner"),
        "SELECT * FROM risks WHERE id=?",
        "INSERT INTO risks (id, description, asset, probability, impact, residual_p, residual_i, treatment, status, control_id, owner) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?) "
        "ON CONFLICT(id) DO UPDATE SET "
        "description=excluded.description, asset=excluded.asset, probability=excluded.probability, impact=excluded.impact, residual_p=excluded.residual_p, residual_i=excluded.residual_i, treatment=excluded.treatment, status=excluded.status, control_id=excluded.control_id, owner=excluded.owner",
    ),
    "documents": (
        ("id", "title", "version", "owner", "review_due", "status"),
        "SELECT * FROM documents WHERE id=?",
        "INSERT INTO documents (id, title, version, owner, review_due, status) VALUES (?, ?, ?, ?, ?, ?) "
        "ON CONFLICT(id) DO UPDATE SET "
        "title=excluded.title, version=excluded.version, owner=excluded.owner, review_due=excluded.review_due, status=excluded.status",
    ),
    "evidence": (
        ("id", "control_id", "title", "reference", "collected", "valid_until", "owner", "status"),
        "SELECT * FROM evidence WHERE id=?",
        "INSERT INTO evidence (id, control_id, title, reference, collected, valid_until, owner, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?) "
        "ON CONFLICT(id) DO UPDATE SET "
        "control_id=excluded.control_id, title=excluded.title, reference=excluded.reference, collected=excluded.collected, valid_until=excluded.valid_until, owner=excluded.owner, status=excluded.status",
    ),
    "actions": (
        ("id", "control_id", "risk_id", "finding", "action", "owner", "due", "status", "verification"),
        "SELECT * FROM actions WHERE id=?",
        "INSERT INTO actions (id, control_id, risk_id, finding, action, owner, due, status, verification) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?) "
        "ON CONFLICT(id) DO UPDATE SET "
        "control_id=excluded.control_id, risk_id=excluded.risk_id, finding=excluded.finding, action=excluded.action, owner=excluded.owner, due=excluded.due, status=excluded.status, verification=excluded.verification",
    ),
    "awareness": (
        ("id", "campaign", "audience", "target", "completed", "due", "owner"),
        "SELECT * FROM awareness WHERE id=?",
        "INSERT INTO awareness (id, campaign, audience, target, completed, due, owner) VALUES (?, ?, ?, ?, ?, ?, ?) "
        "ON CONFLICT(id) DO UPDATE SET "
        "campaign=excluded.campaign, audience=excluded.audience, target=excluded.target, completed=excluded.completed, due=excluded.due, owner=excluded.owner",
    ),
}
