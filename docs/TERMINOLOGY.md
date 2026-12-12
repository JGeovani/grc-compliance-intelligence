# English Technical Naming Standard

## Scope

English is the canonical language for new technical terminology, source identifiers, UI navigation, field labels, security documentation and new artifact names. Use snake_case for Python/SQL/JSON, UPPER_SNAKE_CASE for event and error codes, PascalCase for classes, kebab-case for branch names and new export filenames. Use ISMS (Information Security Management System), not SGSI, in English interfaces.

| Legacy term | English standard |
|---|---|
| Controles e SoA | Controls & SoA (Statement of Applicability) |
| Checklist de requisitos | Requirements Checklist |
| Cobertura ISO | ISO Coverage |
| Matriz de riscos | Risk Matrix |
| Documentos e políticas | Documents & Policies |
| Evidências | Evidence |
| Planos de ação | Action Plans |
| Conscientização | Security Awareness |
| Inteligência e alertas | Intelligence & Alerts |
| Assistente de GRC | GRC Assistant |
| Histórico e exportação | Audit Trail & Exports |
| Conforme / Não conforme | Conforming / Nonconforming |
| Não avaliado | Not assessed |
| Responsável | Owner |
| Ameaça / fronteira de confiança | Threat / Trust Boundary |

## Compatibility policy

The UI uses `terminology.py` to present English labels without altering the values submitted to the backend. Existing SQLite columns, enums, CSV/ZIP paths, JSON contract, benchmark labels, evidence IDs and SHA-256 source bytes remain compatible with v0.4. Original evidence, descriptions, generated analysis and historical documents may remain Portuguese. They are data, not UI labels. No silent translation or rewriting of evidence.

New export download labels use English; legacy internal ZIP filenames remain unchanged until a versioned export schema is introduced. Full migration of persisted enums and historical documents requires explicit migration tests, backups, versioned schemas and re-baselining where appropriate. This is a phased technical naming standard, not a claim of full English localization.

## Review checklist

- Use English for new technical identifiers, titles, error codes and requirements.
- Preserve provenance, exact source excerpts and historical benchmarks.
- Keep display mapping separate from persistence and authorization decisions.
- Do not introduce a migration without compatibility tests.
