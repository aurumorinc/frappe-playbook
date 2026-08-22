import frappe

from frappe_playbook.schemas.todo import ToDoCreateRequest


@frappe.whitelist(allow_guest=False)
def create(
	playbook_execution_name: str,
	template_name: str | None = None,
	callback_url: str | None = None,
	assignee: str | None = None,
	description: str | None = None,
	reference_type: str | None = None,
	reference_name: str | None = None,
	request_body: dict | str | None = None,
) -> str:
	req = ToDoCreateRequest(
		playbook_execution_name=playbook_execution_name,
		template_name=template_name,
		callback_url=callback_url,
		assignee=assignee,
		description=description,
		reference_type=reference_type,
		reference_name=reference_name,
		request_body=request_body,
	)

	if not frappe.db.exists("Playbook Execution", req.playbook_execution_name):
		frappe.throw(
			f"Playbook Execution {req.playbook_execution_name} not found",
			frappe.DoesNotExistError,
		)

	resolved_template = req.template_name
	if resolved_template and not frappe.db.exists("DocType", "ToDo Template"):
		resolved_template = None

	if resolved_template and not frappe.db.exists("ToDo Template", resolved_template):
		resolved_template = None

	todo = frappe.get_doc(
		{
			"doctype": "ToDo",
			"playbook_execution": req.playbook_execution_name,
			"todo_template": resolved_template,
			"callback_url": req.callback_url,
			"allocated_to": req.assignee,
			"description": req.description,
			"reference_type": req.reference_type,
			"reference_name": req.reference_name,
			"status": "Open",
		}
	)

	todo.insert(ignore_permissions=True)
	return todo.name
