from frappe_playbook.jobs.todo import handle_todo_update


def on_update(doc, method=None):
	handle_todo_update(doc, method)
