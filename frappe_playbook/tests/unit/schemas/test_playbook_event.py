from frappe.tests import UnitTestCase

from frappe_playbook.schemas.playbook_event import DocumentEventPayload, PlaybookEventSchema


class TestPlaybookEventSchema(UnitTestCase):
	def test_playbook_event_schema(self):
		schema = PlaybookEventSchema(
			playbook="PB-001",
			reference_doctype="Note",
			reference_name="NOTE-001",
			event_type="on_update",
		)
		self.assertEqual(schema.reference_doctype, "Note")
		self.assertEqual(schema.event_type, "on_update")

	def test_document_event_payload(self):
		payload = DocumentEventPayload(
			doctype="Note",
			name="NOTE-001",
			doc={"title": "Test Note"},
		)
		self.assertEqual(payload.doctype, "Note")
		self.assertEqual(payload.doc["title"], "Test Note")
