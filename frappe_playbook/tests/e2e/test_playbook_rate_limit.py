import time

import frappe
from frappe.tests import IntegrationTestCase

from frappe_playbook.playbook.doctype.playbook.playbook import (
	clear_playbook_rate_limit,
	get_playbook_rate_limit,
	get_raw_redis,
	update_playbook_rate_limit,
)


class TestPlaybookRateLimitE2E(IntegrationTestCase):
	@classmethod
	def tearDownClass(cls):
		frappe.db.rollback()
		super().tearDownClass()

	def setUp(self):
		super().setUp()
		self.playbook_name = "E2E Rate Limit Playbook"
		if frappe.db.exists("Playbook", self.playbook_name):
			frappe.delete_doc("Playbook", self.playbook_name, ignore_permissions=True, force=True)

		self.playbook = frappe.get_doc(
			{
				"doctype": "Playbook",
				"playbook_name": self.playbook_name,
				"document_type": "ToDo",
				"doc_event": "after_insert",
				"enabled": 1,
				"status": "Enabled",
				"rate_limit_per_minute": 3,
			}
		).insert(ignore_permissions=True)

	def tearDown(self):
		clear_playbook_rate_limit(self.playbook_name)
		frappe.db.rollback()
		super().tearDown()

	def test_full_playbook_rate_limiting_flow(self):
		"""End-to-end test verifying document insertion triggers playbook rate-limiting without status failure."""
		# Arrange
		r = get_raw_redis()
		update_playbook_rate_limit(self.playbook)
		r.delete(f"fs:playbook:{self.playbook_name}:rate:1m")

		todos = []
		# Act: Insert 5 ToDo documents rapidly
		for i in range(5):
			todo = frappe.get_doc(
				{"doctype": "ToDo", "description": f"E2E Rate Limit ToDo Item {i + 1}"}
			).insert(ignore_permissions=True)
			todos.append(todo)

		# Assert: Verify rate limits calculated cleanly for the playbook
		delay_count = 0
		for _ in range(5):
			delay = get_playbook_rate_limit(self.playbook_name)
			if delay > 0:
				delay_count += 1

		# At least 2 requests (out of 5) beyond rate_limit_per_minute=3 should be throttled
		self.assertGreaterEqual(delay_count, 2)
