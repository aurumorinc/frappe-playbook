import json
import frappe
from frappe_playbook.playbook.doctype.playbook_execution.playbook_execution import enqueue_trigger_execution

def execute():
    queued_executions = frappe.get_all(
        "Playbook Execution",
        filters={"status": "queued"},
        fields=["name"]
    )
    if not queued_executions:
        return

    active_jobs = frappe.get_all(
        "FS Job",
        filters={"status": ["in", ["queued", "started", "suspended", "deferred"]]},
        fields=["arguments"]
    )
    
    active_execution_names = set()
    for job in active_jobs:
        if job.arguments:
            try:
                args = json.loads(job.arguments) if isinstance(job.arguments, str) else job.arguments
                exec_name = args.get("execution_name")
                if exec_name:
                    active_execution_names.add(exec_name)
            except Exception:
                pass

    count = 0
    for ex in queued_executions:
        if ex.name not in active_execution_names:
            try:
                enqueue_trigger_execution(ex.name)
                count += 1
                if count % 50 == 0 and not frappe.flags.in_test:
                    frappe.db.commit()
            except Exception as e:
                frappe.log_error(f"Error enqueuing trigger execution for {ex.name}: {str(e)}", "Enqueue Trigger Executions Patch Error")

    if count > 0 and not frappe.flags.in_test:
        frappe.db.commit()
