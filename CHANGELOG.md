## Improvements

- **Module Path Migration**: Updated all internal module paths from `frappe_playbook` to `frappe_n8n` across the codebase. Commit refs: [5ae0c3d](https://github.com/aurumorinc/frappe-playbook/commit/5ae0c3d0).
- **Document Lifecycle Method Invocation**: Replaced direct `enqueue_trigger_execution` function calls with standard document lifecycle method invocations (`after_insert` via `run_method`) to improve encapsulation. Commit refs: [f0e079c](https://github.com/aurumorinc/frappe-playbook/commit/f0e079c3).
- **Execution Flow Refactoring**: Refactored execution triggers to leverage native Frappe ORM hooks rather than standalone utility calls. Commit refs: [6266481](https://github.com/aurumorinc/frappe-playbook/commit/6266481e).
