# Security and responsible use

## Reporting a vulnerability

Open a private security advisory on this repository (Security tab, Report a vulnerability). Please do not post details in a public issue.

## Design principles

- AI-generated widget layouts are data validated against an allow-list, never code.
- The backend binds to 127.0.0.1 by default, rate limits requests, and does not log or store prompts or specs.
- API keys belong in environment variables on the machine running the backend, never in the repository.

## Responsible use

WidgetEz is a habit tracker, not medical advice. The default goal formula is an illustrative convention. People with kidney or heart conditions, pregnancy, or medical fluid restrictions must follow their clinician's guidance.
