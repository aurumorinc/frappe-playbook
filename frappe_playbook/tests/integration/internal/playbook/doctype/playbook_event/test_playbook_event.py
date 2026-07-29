import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import add_days, now_datetime
from unittest.mock import patch, MagicMock
from frappe_playbook.playbook.doctype.playbook.playbook import create_playbook_event
from frappe_playbook.playbook.doctype.playbook_event.playbook_event import create_playbook_executions, cleanup_old_playbook_events

class TestPlaybookEvent(IntegrationTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        if not frappe.db.exists("DocType", "ToDo"):
            frappe.throw("ToDo DocType not found")

    @classmethod
    def tearDownClass(cls):
        frappe.db.rollback()
        super().tearDownClass()

    def tearDown(self):
        frappe.db.rollback()

    def test_create_playbook_event_on_insert(self):
        # Create active playbook
        playbook = frappe.get_doc({
            "doctype": "Playbook",
            "playbook_name": "Test Event Insert",
            "document_type": "ToDo",
            "doc_event": "after_insert",
            "status": "Enabled",
            "enabled": 1
        }).insert(ignore_links=True)

        # Insert a ToDo
        todo = frappe.get_doc({
            "doctype": "ToDo",
            "description": "Test Insert Event"
        }).insert(ignore_links=True)

        # Check if Playbook Event was created
        events = frappe.get_all("Playbook Event", filters={"reference_doctype": "ToDo", "reference_name": todo.name, "event_type": "after_insert"})
        self.assertTrue(len(events) > 0)

        # Check that Playbook Execution was created synchronously with status queued
        executions = frappe.get_all("Playbook Execution", filters={"playbook_event": events[0].name}, fields=["status"])
        self.assertEqual(len(executions), 1)
        self.assertEqual(executions[0].status, "queued")

    def test_no_event_if_no_active_playbook(self):
        # Ensure no active playbooks for ToDo Save
        frappe.db.set_value("Playbook", {"document_type": "ToDo", "doc_event": "on_update"}, "enabled", 0)

        todo = frappe.get_doc({
            "doctype": "ToDo",
            "description": "Test No Event"
        }).insert(ignore_links=True)
        
        # Update to trigger Save
        todo.description = "Updated"
        todo.save()

        events = frappe.get_all("Playbook Event", filters={"reference_doctype": "ToDo", "reference_name": todo.name, "event_type": "on_update"})
        self.assertEqual(len(events), 0)

    def test_no_event_for_ignored_doctypes(self):
        playbook = frappe.get_doc({
            "doctype": "Playbook",
            "playbook_name": "Test Ignored Doctype",
            "document_type": "Error Log",
            "doc_event": "after_insert",
            "status": "Enabled",
            "enabled": 1
        }).insert(ignore_links=True)

        error_log = frappe.get_doc({
            "doctype": "Error Log",
            "error": "Test Error"
        }).insert(ignore_links=True)

        events = frappe.get_all("Playbook Event", filters={"reference_doctype": "Error Log", "reference_name": error_log.name})
        self.assertEqual(len(events), 0)

    def test_no_event_during_import(self):
        playbook = frappe.get_doc({
            "doctype": "Playbook",
            "playbook_name": "Test Import Flag",
            "document_type": "ToDo",
            "doc_event": "after_insert",
            "status": "Enabled",
            "enabled": 1
        }).insert(ignore_links=True)

        frappe.flags.in_import = True
        try:
            todo = frappe.get_doc({
                "doctype": "ToDo",
                "description": "Test Import"
            }).insert(ignore_links=True)
        finally:
            frappe.flags.in_import = False

        events = frappe.get_all("Playbook Event", filters={"reference_doctype": "ToDo", "reference_name": todo.name, "event_type": "after_insert"})
        self.assertEqual(len(events), 0)

    def test_create_playbook_executions_synchronous(self):
        playbook = frappe.get_doc({
            "doctype": "Playbook",
            "playbook_name": "Test Create Executions Sync",
            "document_type": "ToDo",
            "doc_event": "after_insert",
            "status": "Enabled",
            "enabled": 1
        }).insert(ignore_links=True)

        todo = frappe.get_doc({
            "doctype": "ToDo",
            "description": "Test Create Executions Sync"
        }).insert(ignore_links=True)

        event = frappe.get_doc({
            "doctype": "Playbook Event",
            "playbook": playbook.name,
            "reference_doctype": "ToDo",
            "reference_name": todo.name,
            "event_type": "after_insert"
        }).insert(ignore_links=True)

        create_playbook_executions(event.name)

        executions = frappe.get_all("Playbook Execution", filters={"playbook_event": event.name}, fields=["status"])
        self.assertTrue(len(executions) >= 1)
        self.assertEqual(executions[0].status, "queued")

    def test_cleanup_old_playbook_events(self):
        playbook = frappe.get_doc({
            "doctype": "Playbook",
            "playbook_name": "Test Cleanup Old Events",
            "document_type": "ToDo",
            "doc_event": "after_insert",
            "status": "Enabled",
            "enabled": 1
        }).insert(ignore_links=True)

        todo = frappe.get_doc({
            "doctype": "ToDo",
            "description": "Test Cleanup"
        }).insert(ignore_links=True)

        old_event = frappe.get_doc({
            "doctype": "Playbook Event",
            "playbook": playbook.name,
            "reference_doctype": "ToDo",
            "reference_name": todo.name,
            "event_type": "after_insert"
        }).insert(ignore_links=True)

        # Backdate creation by 31 days
        old_time = add_days(now_datetime(), -31)
        frappe.db.set_value("Playbook Event", old_event.name, "creation", old_time)

        cleanup_old_playbook_events()

        self.assertFalse(frappe.db.exists("Playbook Event", old_event.name))
