# Changelog v16.1.0

## Breaking Changes

* **Execution Replay & Idempotency**
  Remove idempotency keys in favor of document names, flatten payload structures, and add Replay/Debug functionality (Commits: [2092bb4](https://github.com/aurumorinc/frappe-playbook/commit/2092bb4d), [6aa1f40](https://github.com/aurumorinc/frappe-playbook/commit/6aa1f40b)).
* **Removal of idempotency keys and external provider dependencies**
  Severity: high. Affected: Removal of idempotency keys and external provider dependencies. Migration: Update any client implementations relying on idempotency keys to use document names, and remove external provider integration dependencies.

## Features

* **Playbook Executions**
  Add failed status, replay functionality for terminal states, and backend support for re-enqueueing executions (Commits: [857907e](https://github.com/aurumorinc/frappe-playbook/commit/857907ea), [a054da2](https://github.com/aurumorinc/frappe-playbook/commit/a054da26)).
* **Playbook Event Management**
  Add support for waiting on playbook enable events, cascade deletion of events/executions, and improved status validation (Commits: [0f1806b](https://github.com/aurumorinc/frappe-playbook/commit/0f1806b7), [06e3a2d](https://github.com/aurumorinc/frappe-playbook/commit/06e3a2d0), [bdc3f58](https://github.com/aurumorinc/frappe-playbook/commit/bdc3f582)).
* **Event Cleanup Task**
  Add scheduled daily task to clean up old playbook events (Commit: [7997819](https://github.com/aurumorinc/frappe-playbook/commit/79978192)).
* **Playbook Architecture**
  Establish foundational project structure, core DocTypes, test suite, and node synchronization (Commits: [06056f9](https://github.com/aurumorinc/frappe-playbook/commit/06056f92), [f7e6aa8](https://github.com/aurumorinc/frappe-playbook/commit/f7e6aa81), [11122f0](https://github.com/aurumorinc/frappe-playbook/commit/11122f02)).

## Improvements

* **Test Suite Reorganization**
  Move integration tests to dedicated directory and refine test lifecycle hooks for better isolation (Commits: [3221625](https://github.com/aurumorinc/frappe-playbook/commit/3221625a), [c985aeb](https://github.com/aurumorinc/frappe-playbook/commit/c985aeb6), [40efbef](https://github.com/aurumorinc/frappe-playbook/commit/40efbef2)).
* **Error Message Dialogs**
  Update success and failure dialogs to use server-provided response titles (Commits: [3221625](https://github.com/aurumorinc/frappe-playbook/commit/3221625a), [c985aeb](https://github.com/aurumorinc/frappe-playbook/commit/c985aeb6), [0fe25c3](https://github.com/aurumorinc/frappe-playbook/commit/0fe25c31)).
* **Execution Logic Simplification**
  Remove external provider integration layer, simplify playbook execution and event handling logic, and update related tests (Commits: [296fffb](https://github.com/aurumorinc/frappe-playbook/commit/296fffbe), [5d1b620](https://github.com/aurumorinc/frappe-playbook/commit/5d1b6200), [e19c303](https://github.com/aurumorinc/frappe-playbook/commit/e19c303c)).

## Fixes

* **Trigger Execution Migration**
  Add migration patch to enqueue queued trigger executions after model synchronization and correct test assertion paths (Commits: [0ada24c](https://github.com/aurumorinc/frappe-playbook/commit/0ada24c1), [9508322](https://github.com/aurumorinc/frappe-playbook/commit/9508322b), [9286703](https://github.com/aurumorinc/frappe-playbook/commit/9286703a)).
* **Required Apps Configuration**
  Include frappe_action in required_apps list in hooks (Commits: [c72136f](https://github.com/aurumorinc/frappe-playbook/commit/c72136f6), [8647ccf](https://github.com/aurumorinc/frappe-playbook/commit/8647ccf7)).

## Infrastructure

* **Automated Release Workflow**
  Add GitHub Actions release workflow, bumpver configuration, and versioning analysis rules (Commits: [5c2b835](https://github.com/aurumorinc/frappe-playbook/commit/5c2b8352), [b38cc7f](https://github.com/aurumorinc/frappe-playbook/commit/b38cc7f7), [12852dc](https://github.com/aurumorinc/frappe-playbook/commit/12852dcd)).

## Docs

* **Pull Request Template**
  Add standardized PR template following Conventional Commits (Commit: [b32b21e](https://github.com/aurumorinc/frappe-playbook/commit/b32b21e3)).
