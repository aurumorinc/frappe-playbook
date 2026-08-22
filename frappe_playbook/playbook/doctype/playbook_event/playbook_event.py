import frappe
from frappe.model.document import Document

from frappe_playbook.jobs.playbook_event import (
	cleanup_old_playbook_events,
	create_playbook_event,
	create_playbook_executions,
)


class PlaybookEvent(Document):
	def after_insert(self):
		create_playbook_executions(self.name)

	def on_trash(self):
		executions = frappe.get_all(
			"Playbook Execution", filters={"playbook_event": self.name}, fields=["name"]
		)
		for ex in executions:
			try:
				doc = frappe.get_doc("Playbook Execution", ex.name)
				doc.delete()
			except Exception as e:
				frappe.log_error(
					f"Error deleting cascade execution {ex.name} from event {self.name}: {e!s}",
					"Playbook Event Cascade Delete Error",
				)
