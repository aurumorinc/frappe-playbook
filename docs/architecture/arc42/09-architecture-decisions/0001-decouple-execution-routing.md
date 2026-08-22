# ADR 0001: Decouple Playbook Execution Routing

## Status
Accepted

## Date
2026-08-06

## Context
The `frappe_playbook` application acts as a provider-agnostic framework for executing automated playbooks. However, previously, it contained internal logic to automatically enqueue executions for a dummy method, forcing provider plugins (like `frappe_n8n`) to override these methods via Frappe's `override_whitelisted_methods` and `controller_events`. This created tight coupling, confusing background job traces, and violated the framework's provider-agnostic goals.

## Decision
We removed the native `after_insert` enqueue logic from the `Playbook Execution` model entirely. The framework will no longer enqueue or process executions natively. Instead, provider plugins must subscribe to the `after_insert` hook of the `Playbook Execution` document via standard `doc_events`.

## Consequences
### Positive
- `frappe_playbook` is strictly decoupled from provider execution implementations.
- Provider apps have full control over how they trigger and manage execution jobs.
- Background jobs correctly display the execution path of the provider (e.g., `frappe_n8n...trigger_execution`), improving observability.

### Negative & Risks
- If a user installs `frappe_playbook` without any provider plugin, Playbook Executions will remain in a "queued" state indefinitely.
- **Mitigation strategy**: Document that `frappe_playbook` requires a companion provider plugin (like `frappe_n8n`) to function.