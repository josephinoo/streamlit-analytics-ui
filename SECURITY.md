# Security Policy

## Supported Versions

| Version | Supported |
| :--- | :--- |
| 0.1.x | Yes |

## Data & Privacy Posture

- **Air-gapped by default**: Core analytics, profiling, anomaly detection, and `ask_ai` run 100% locally without external API calls or API keys.
- **PII Guardrail**: When a custom `ChatProvider` is passed to `sau.ask_ai(..., mask_pii_for_provider=True)`, detected PII columns (email, credit card, IBAN, SSN-like patterns) are masked automatically before leaving the local process.
- **RBAC & Audit**: Use `sau.AccessPolicy` and `sau.JsonLineAuditLogger` (or a custom `AuditLogger`) to enforce column-level access and track data exports.

## Reporting a Vulnerability

Please report security vulnerabilities responsibly via GitHub Security Advisories or by opening a private report to the maintainers. Do not open public issues for unpatched security vulnerabilities.
