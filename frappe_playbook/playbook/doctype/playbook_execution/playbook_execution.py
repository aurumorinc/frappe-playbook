import frappe
from frappe.model.document import Document

from frappe_playbook.jobs.playbook_execution import (
	cancel_execution,
	execute_playbook,
	queue_resume_execution,
)


class PlaybookExecution(Document):
	def autoname(self):
		if not self.name:
			self.name = frappe.generate_hash(length=10)

	def validate(self):
		old_doc = self.get_doc_before_save()
		if old_doc:
			valid_transitions = {
				"queued": ["running", "waiting", "failed", "canceled"],
				"running": ["waiting", "success", "error", "canceled"],
				"waiting": ["running", "success", "error", "canceled"],
				"success": ["queued"],
				"error": ["queued"],
				"failed": ["queued"],
				"canceled": ["queued"],
			}
			if self.status != old_doc.status and self.status not in valid_transitions.get(old_doc.status, []):
				frappe.throw(f"Invalid status transition from {old_doc.status} to {self.status}")

	def on_update(self):
		pass

	def cancel(self):
		if self.status in ["canceled", "success", "error", "failed"]:
			return False

		frappe.bulk_cancel([["arguments", "like", f"%{self.name}%"]])

		self.status = "canceled"
		self.save(ignore_permissions=True)
		if not frappe.flags.in_test:
			frappe.db.commit()
		return True

	def delete(self):
		if self.status in ["running", "waiting", "queued"]:
			self.cancel()

		frappe.bulk_delete([["arguments", "like", f"%{self.name}%"]])

		super().delete()


@frappe.whitelist()
def trigger_execution(execution_name):
	pass


def test_run(playbook_name, reference_doctype, reference_name, payload, execution_name):
	pass


@frappe.whitelist()
def get_debug_url(execution_name):
	return None


@frappe.whitelist()
def replay(execution_name):
	doc = frappe.get_doc("Playbook Execution", execution_name)
	if doc.status not in ["success", "failed", "error", "canceled"]:
		frappe.throw(
			f"Cannot replay execution in '{doc.status}' status. Replay is only allowed when execution is finished."
		)

	doc.status = "queued"
	doc.save(ignore_permissions=True)
	doc.run_method("after_insert")
