# Security Policy

ResearchCritic is a prompt and schema project. The main security risks are not arbitrary code execution by this repository, but unsafe integrations around file access, unpublished manuscripts, and external model providers.

## Supported Versions

| Version | Supported |
|---|---|
| 1.x | Yes |

## Reporting a Vulnerability

Open a private security advisory or contact the maintainers before public disclosure if you find:

- prompt behavior that encourages fabrication of citations or evidence
- unsafe file-path handling in a downstream implementation
- prompt-injection patterns that cause unauthorized file access
- privacy leaks involving paper text or saved reports
- misleading behavior in confidential peer-review settings

## Integration Security Requirements

Implementers of `save_markdown`, `load_paper`, or `list_analysis_files` must enforce:

- allowlisted directories
- path traversal prevention
- file-size limits
- UTF-8 text handling
- no shell execution
- explicit user confirmation before saving
- no overwrite by default
- privacy disclosure for external model use

## Sensitive Use

Do not use a public deployment for confidential manuscripts, grant applications, private peer reviews, clinical data, trade secrets, or unpublished datasets unless your deployment meets the applicable confidentiality and compliance requirements.

