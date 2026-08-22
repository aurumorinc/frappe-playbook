import time

import frappe
from frappe.tests import IntegrationTestCase

from frappe_playbook.migrate import after_migrate
from frappe_playbook.playbook.doctype.playbook.playbook import (
	clear_playbook_rate_limit,
	create_playbook_rate_limit,
	get_playbook_rate_limit,
	get_raw_redis,
	update_all_playbook_rate_limits,
	update_playbook_rate_limit,
)


class TestPlaybookRateLimitIntegration(IntegrationTestCase):
	@classmethod
	def tearDownClass(cls):
		frappe.db.rollback()
		super().tearDownClass()

	def setUp(self):
		super().setUp()
		self.playbook_name = "IT Rate Limit Playbook"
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
				"rate_limit_per_minute": 2,
			}
		).insert(ignore_permissions=True)

	def tearDown(self):
		clear_playbook_rate_limit(self.playbook_name)
		frappe.db.rollback()
		super().tearDown()

	def test_update_and_create_playbook_rate_limit_integration(self):
		"""Test update_playbook_rate_limit and create_playbook_rate_limit methods write Redis state."""
		r = get_raw_redis()
		key = f"fs:playbook:{self.playbook_name}:config"
		r.delete(key)

		update_playbook_rate_limit(self.playbook)
		self.assertTrue(bool(r.exists(key)))

		r.delete(key)
		create_playbook_rate_limit(self.playbook)
		self.assertTrue(bool(r.exists(key)))

	def test_update_all_playbook_rate_limits_integration(self):
		"""Test update_all_playbook_rate_limits populates Redis keys for all enabled playbooks."""
		r = get_raw_redis()
		key = f"fs:playbook:{self.playbook_name}:config"
		r.delete(key)

		update_all_playbook_rate_limits()

		self.assertTrue(bool(r.exists(key)))
		config = r.hgetall(key)
		config = {
			k.decode() if isinstance(k, bytes) else k: v.decode() if isinstance(v, bytes) else v
			for k, v in config.items()
		}
		self.assertEqual(config.get("rate_limit_per_minute"), "2")

	def test_clear_playbook_rate_limit_integration(self):
		"""Test clear_playbook_rate_limit removes config key from Redis."""
		r = get_raw_redis()
		update_playbook_rate_limit(self.playbook)
		key = f"fs:playbook:{self.playbook_name}:config"
		self.assertTrue(bool(r.exists(key)))

		clear_playbook_rate_limit(self.playbook_name)
		self.assertFalse(bool(r.exists(key)))

	def test_after_migrate_rehydration(self):
		"""Test after_migrate() rehydrates all enabled playbook rate limit keys in Redis."""
		r = get_raw_redis()
		key = f"fs:playbook:{self.playbook_name}:config"
		r.delete(key)
		self.assertFalse(bool(r.exists(key)))

		after_migrate()

		self.assertTrue(bool(r.exists(key)))
		config = r.hgetall(key)
		config = {
			k.decode() if isinstance(k, bytes) else k: v.decode() if isinstance(v, bytes) else v
			for k, v in config.items()
		}
		self.assertEqual(config.get("rate_limit_per_minute"), "2")

	def test_get_playbook_rate_limit_throttling_delay(self):
		"""Test get_playbook_rate_limit defers executions once limit per minute is reached."""
		r = get_raw_redis()
		update_playbook_rate_limit(self.playbook)
		r.delete(f"fs:playbook:{self.playbook_name}:rate:1m")

		delay1 = get_playbook_rate_limit(self.playbook_name)
		delay2 = get_playbook_rate_limit(self.playbook_name)

		delay3 = get_playbook_rate_limit(self.playbook_name)

		self.assertEqual(delay1, 0.0)
		self.assertEqual(delay2, 0.0)
		self.assertGreater(delay3, time.time())
