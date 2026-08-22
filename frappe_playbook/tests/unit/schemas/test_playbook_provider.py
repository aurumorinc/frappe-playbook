from frappe.tests import UnitTestCase

from frappe_playbook.schemas.playbook_provider import PlaybookProviderSchema


class TestPlaybookProviderSchema(UnitTestCase):
	def test_provider_schema(self):
		schema = PlaybookProviderSchema(provider_name="n8n", enabled=1, is_default=1)
		self.assertEqual(schema.provider_name, "n8n")
		self.assertEqual(schema.is_default, 1)
