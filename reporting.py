"""Exportações de revisão: apenas registros sintéticos e metadados."""
from datetime import date, datetime, timezone
from io import BytesIO
from zipfile import ZipFile, ZIP_DEFLATED
import hashlib
import json
import pandas as pd
import core


def safe_csv(frame):
    """Neutraliza células que planilhas podem interpretar como fórmulas."""
    def escape(value):
        if isinstance(value, str) and (value.lstrip().startswith(('=', '+', '-', '@')) or value.startswith(('\t', '\r', '\n'))):
            return "'" + value
        return value
    return frame.apply(lambda col: col.map(escape)).to_csv(index=False).encode('utf-8-sig')


def audit_pack(snapshot, today=None):
    """Pacote de revisão com manifesto de integridade, não prova de auditoria."""
    today = today or date.today()
    files = {f'{name}.csv': safe_csv(snapshot[name]) for name in core.TABLES}
    files['alertas.csv'] = safe_csv(core.alerts(snapshot, today))
    files['indicadores.json'] = json.dumps(core.metrics(snapshot, today), ensure_ascii=False, indent=2).encode('utf-8')
    files['LEIA-ME.txt'] = ('Dados sintéticos. Amostra de controles e requisitos; não comprova conformidade integral. '
        'Arquivos CSV contêm registros e referências, não os anexos originais. '
        'O manifesto permite detectar alterações nos arquivos após a exportação, mas não autentica autoria ou conteúdo.\n').encode('utf-8')
    manifest = {'schema_version': 1, 'reference_date': today.isoformat(),
                'created_at_utc': datetime.now(timezone.utc).isoformat(), 'synthetic_data': True,
                'files': {name: hashlib.sha256(content).hexdigest() for name, content in files.items()}}
    out = BytesIO()
    with ZipFile(out, 'w', ZIP_DEFLATED) as archive:
        for name, content in files.items(): archive.writestr(name, content)
        archive.writestr('manifest.json', json.dumps(manifest, ensure_ascii=False, indent=2))
    return out.getvalue()
