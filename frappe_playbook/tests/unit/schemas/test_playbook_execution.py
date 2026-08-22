from frappe.tests import UnitTestCase

from frappe_playbook.schemas.playbook_execution import (
	ExecutionResumePayload,
	PlaybookExecutionSchema,
)


class TestPlaybookExecutionSchema(UnitTestCase):
	def test_execution_schema(self):
		schema = PlaybookExecutionSchema(
			name="EXEC-001",
			playbook="PB-001",
			reference_doctype="Note",
			reference_name="NOTE-001",
			status="queued",
		)
		self.assertEqual(schema.name, "EXEC-001")
		self.assertEqual(schema.status, "queued")

	def test_resume_payload(self):
		payload = ExecutionResumePayload(
			execution_name="EXEC-001",
			response_body={"action": "approved"},
		)
		self.assertEqual(payload.execution_name, "EXEC-001")
		self.assertEqual(payload.response_body["action"], "approved")
