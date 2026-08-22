from frappe.tests import UnitTestCase

from frappe_playbook.schemas.playbook import PlaybookRateLimitSchema, PlaybookSchema


class TestPlaybookSchema(UnitTestCase):
	def test_rate_limit_schema(self):
		schema = PlaybookRateLimitSchema(rate_limit_per_minute=60, rate_limit_per_hour=1000)
		self.assertEqual(schema.rate_limit_per_minute, 60)
		self.assertEqual(schema.rate_limit_per_hour, 1000)
		self.assertIsNone(schema.rate_limit_per_second)

	def test_playbook_schema_instantiation(self):
		schema = PlaybookSchema(
			name="PB-001",
			playbook_name="Order Workflow",
			document_type="Sales Order",
			doc_event="on_submit",
			enabled=1,
			status="Enabled",
			provider="n8n",
		)
		self.assertEqual(schema.name, "PB-001")
		self.assertEqual(schema.document_type, "Sales Order")
