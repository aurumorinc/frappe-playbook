import frappe

from frappe_playbook.jobs.playbook_execution import queue_resume_execution


def handle_todo_update(doc, method=None):
	if doc.status == "Closed" and doc.has_value_changed("status") and doc.playbook_execution:
		if not frappe.db.exists("Playbook Execution", doc.playbook_execution):
			return
		status = frappe.db.get_value("Playbook Execution", doc.playbook_execution, "status")
		if status == "canceled":
			return
		execution_doc = frappe.get_doc("Playbook Execution", doc.playbook_execution)
		queue_resume_execution(execution_doc, doc.response_body)
