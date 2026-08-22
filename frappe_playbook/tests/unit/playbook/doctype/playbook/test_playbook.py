import unittest
from unittest.mock import MagicMock, call, patch

import frappe

from frappe_playbook.playbook.doctype.playbook.playbook import trigger_test_execution


class TestPlaybookTestExecutionUnit(unittest.TestCase):
	pass


from frappe.tests import UnitTestCase

from frappe_playbook.playbook.doctype.playbook.playbook import (
	clear_playbook_rate_limit,
	create_playbook_event,
	get_playbook_rate_limit,
	update_playbook_rate_limit,
)


class TestPlaybookRateLimitUnit(UnitTestCase):
	@classmethod
	def tearDownClass(cls):
		frappe.db.rollback()
		super().tearDownClass()

	def setUp(self):
		super().setUp()
		self.playbook_name = "UT Rate Limit Playbook"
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
				"rate_limit_per_minute": 5,
			}
		).insert(ignore_permissions=True)

	def tearDown(self):
		clear_playbook_rate_limit(self.playbook_name)
		frappe.db.rollback()
		super().tearDown()

	def test_update_playbook_rate_limit_syncs_redis(self):
		"""Test syncing playbook rate limit fields to Redis hash fs:playbook:<name>:config."""
		# Act
		update_playbook_rate_limit(self.playbook)

		# Assert
		from frappe_playbook.playbook.doctype.playbook.playbook import get_raw_redis

		redis_client = get_raw_redis()
		key = f"fs:playbook:{self.playbook_name}:config"
		config = redis_client.hgetall(key)

		config = {
			k.decode() if isinstance(k, bytes) else k: v.decode() if isinstance(v, bytes) else v
			for k, v in config.items()
		}
		self.assertEqual(config.get("rate_limit_per_minute"), "5")

	def test_clear_playbook_rate_limit_deletes_redis_key(self):
		"""Test clearing playbook rate limit removes key from Redis."""
		# Arrange
		from frappe_playbook.playbook.doctype.playbook.playbook import get_raw_redis

		redis_client = get_raw_redis()
		update_playbook_rate_limit(self.playbook)
		key = f"fs:playbook:{self.playbook_name}:config"
		self.assertTrue(bool(redis_client.exists(key)))

		# Act
		clear_playbook_rate_limit(self.playbook_name)

		# Assert
		self.assertFalse(bool(redis_client.exists(key)))

	def test_get_playbook_rate_limit_sliding_window(self):
		"""Test sliding window evaluation allows up to limit and delays beyond."""
		# Arrange
		from frappe_playbook.playbook.doctype.playbook.playbook import get_raw_redis

		redis_client = get_raw_redis()
		update_playbook_rate_limit(self.playbook)

		redis_client.delete(f"fs:playbook:{self.playbook_name}:rate:1m")

		# Act & Assert: First 5 requests should return 0 (within limit)
		for _ in range(5):
			delay_until = get_playbook_rate_limit(self.playbook_name)
			self.assertEqual(delay_until, 0.0)

		# 6th request should return timestamp > 0 (throttled)
		delay_until = get_playbook_rate_limit(self.playbook_name)
		self.assertGreater(delay_until, 0.0)


class TestPlaybookEvents(UnitTestCase):
	@classmethod
	def tearDownClass(cls):
		frappe.db.rollback()
		super().tearDownClass()

	def setUp(self):
		super().setUp()
		# Create a mock playbook for our tests
		self.playbook = frappe.get_doc(
			{
				"doctype": "Playbook",
				"playbook_name": "Test Webhook Options Playbook",
				"document_type": "ToDo",
				"doc_event": "after_insert",
				"enabled": 1,
				"status": "Enabled",
			}
		).insert(ignore_permissions=True)

	def tearDown(self):
		frappe.db.rollback()
		super().tearDown()

	def test_event_mapping_consistency(self):
		"""Test 1: Event Mapping Consistency - matches exactly"""
		# Arrange
		todo = frappe.get_doc({"doctype": "ToDo", "description": "Test ToDo for Playbook"}).insert(
			ignore_permissions=True
		)

		# Act: manually call the event function
		create_playbook_event(todo, "after_insert")

		# Assert: verify event was created
		events = frappe.get_all(
			"Playbook Event",
			filters={"reference_doctype": "ToDo", "reference_name": todo.name, "event_type": "after_insert"},
		)
		self.assertTrue(len(events) > 0, "Playbook Event was not created for after_insert")

	def test_ignored_methods(self):
		"""Test 2: Ignored Methods - mismatched method creates no events"""
		# Arrange
		todo = frappe.get_doc({"doctype": "ToDo", "description": "Test ToDo 2"}).insert(
			ignore_permissions=True
		)

		# Act: call with a method that the playbook is NOT configured for
		create_playbook_event(todo, "on_submit")

		# Assert
		events = frappe.get_all(
			"Playbook Event",
			filters={"reference_doctype": "ToDo", "reference_name": todo.name, "event_type": "on_submit"},
		)
		self.assertEqual(len(events), 0, "Playbook Event should NOT have been created")

	def test_disabled_playbook_ignore(self):
		"""Test 3: Disabled Playbook Ignore"""
		# Arrange: create a disabled playbook
		frappe.get_doc(
			{
				"doctype": "Playbook",
				"playbook_name": "Test Disabled Playbook",
				"document_type": "ToDo",
				"doc_event": "on_trash",
				"enabled": 0,
				"status": "Disabled",
			}
		).insert(ignore_permissions=True)

		todo = frappe.get_doc({"doctype": "ToDo", "description": "Test ToDo 3"}).insert(
			ignore_permissions=True
		)

		# Act
		create_playbook_event(todo, "on_trash")

		# Assert
		events = frappe.get_all(
			"Playbook Event",
			filters={"reference_doctype": "ToDo", "reference_name": todo.name, "event_type": "on_trash"},
		)
		self.assertEqual(len(events), 0, "Disabled playbooks should not create events")
