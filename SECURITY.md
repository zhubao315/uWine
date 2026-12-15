# Security policy

## Supported versions

Only `v0.0.x` is currently maintained.

## Reporting

Do **not** open a public issue for a vulnerability. Use GitHub's private security
advisory flow, or contact the maintainers directly. Include: affected path, impact,
reproduction steps, and a suggested fix if you have one.

## What is in scope

- `apps/site/`: XSS through data files, unsafe external links, dependency vulnerabilities.
- `pipelines/`: path traversal when reading `data/raw/`, unsafe YAML loading, command
  injection through CLI arguments.
- CI/CD: secret leakage, workflow injection (`pull_request_target`), unpinned actions.

## Hard rules for this repository

1. No API keys, tokens, or credentials in any committed file, including workflows.
2. Use `yaml.safe_load`, never `yaml.load`.
3. `GITHUB_TOKEN` permissions follow least privilege (`contents: read` by default;
   `contents: write` only where a PR must be created, never for arbitrary forks).
4. Never build a workflow that executes untrusted issue/PR text as shell code.
5. Site data is treated as untrusted input and escaped by the template layer.

## Response target

Acknowledgement within 7 days; a fix or mitigation plan within 30 days for confirmed
issues affecting published data or the deploy pipeline.
