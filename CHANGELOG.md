## New Features

- **Playbook Execution and Job Orchestration**: Added core playbook execution logic, job orchestration, and Pydantic validation schemas ([6fdba049](https://github.com/aurumorcom/frappe-playbook/commit/6fdba049)).
- **Redis-Backed Rate Limiting**: Implemented rate limiting backed by Redis, complete with new configuration fields and comprehensive test coverage ([7f123db3](https://github.com/aurumorcom/frappe-playbook/commit/7f123db3), [cdccd06e](https://github.com/aurumorcom/frappe-playbook/commit/cdccd06e)).

## Infrastructure

- **Release Tooling Migration**: Migrated version management from bumpver to bumpversion using a new `bumpversion.toml` configuration and added a GitHub Actions workflow for automated release tagging ([f01273aa](https://github.com/aurumorcom/frappe-playbook/commit/f01273aa)).

## Docs

- **Execution Routing Architectural Decision Record**: Published an ADR detailing the removal of native execution enqueuing from the Playbook Execution model, delegating execution triggering to provider plugins ([8216c1fb](https://github.com/aurumorcom/frappe-playbook/commit/8216c1fb)).
