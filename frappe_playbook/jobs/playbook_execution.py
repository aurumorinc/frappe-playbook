import frappe


def execute_playbook(execution_name: str) -> None:
	"""FastStream-orchestrated job entry point for Playbook Execution."""
	pass


def queue_resume_execution(execution_doc, response_body):
	if isinstance(execution_doc, str):
		execution_name = execution_doc
	else:
		execution_name = execution_doc.name

	if not frappe.db.exists("Playbook Execution", execution_name):
		return
	status = frappe.db.get_value("Playbook Execution", execution_name, "status")
	if status == "canceled":
		return

	if isinstance(execution_doc, str):
		execution_doc = frappe.get_doc("Playbook Execution", execution_name)

	frappe.publish_event(key=f"playbook_resume:{execution_doc.name}", argument={"response": response_body})


def cancel_execution(execution_name: str) -> bool:
	if not frappe.db.exists("Playbook Execution", execution_name):
		return False

	doc = frappe.get_doc("Playbook Execution", execution_name)
	if doc.status in ["canceled", "success", "error", "failed"]:
		return False

	frappe.bulk_cancel([["arguments", "like", f"%{doc.name}%"]])

	doc.status = "canceled"
	doc.save(ignore_permissions=True)
	if not frappe.flags.in_test:
		frappe.db.commit()
	return True
