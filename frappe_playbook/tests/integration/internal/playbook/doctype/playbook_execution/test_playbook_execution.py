import frappe
from frappe.tests import IntegrationTestCase
from unittest.mock import patch, MagicMock
from frappe_playbook.playbook.doctype.playbook_execution.playbook_execution import enqueue_trigger_execution

class TestPlaybookExecution(IntegrationTestCase):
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

    def test_valid_status_transition(self):
        playbook = frappe.get_doc({
            "doctype": "Playbook",
            "playbook_name": "Test Playbook",
            "document_type": "ToDo",
            "doc_event": "after_insert",
            "provider": "",
            "status": "Enabled",
            "enabled": 1
        }).insert(ignore_permissions=True)
        playbook.db_set("provider", "")
        todo = frappe.get_doc({"doctype": "ToDo", "description": "test"}).insert()

        execution = frappe.get_doc({
            "doctype": "Playbook Execution",
            "playbook": playbook.name,
            "reference_doctype": "ToDo",
            "reference_name": todo.name,
            "status": "queued"
        }).insert(ignore_permissions=True, ignore_links=True)

        execution.status = "running"
        execution.save()
        self.assertEqual(execution.status, "running")

    def test_invalid_status_transition(self):
        playbook = frappe.get_doc({
            "doctype": "Playbook",
            "playbook_name": "Test Playbook Invalid",
            "document_type": "ToDo",
            "doc_event": "after_insert",
            "provider": "",
            "status": "Enabled",
            "enabled": 1
        }).insert(ignore_permissions=True)
        playbook.db_set("provider", "")
        todo = frappe.get_doc({"doctype": "ToDo", "description": "test"}).insert()

        execution = frappe.get_doc({
            "doctype": "Playbook Execution",
            "playbook": playbook.name,
            "reference_doctype": "ToDo",
            "reference_name": todo.name,
            "status": "success"
        }).insert(ignore_permissions=True, ignore_links=True)

        execution.status = "running"
        with self.assertRaises(frappe.exceptions.ValidationError) as context:
            execution.save()
        self.assertIn("Invalid status transition", str(context.exception))

    @patch("frappe_playbook.playbook.doctype.playbook_execution.playbook_execution.enqueue")
    def test_enqueue_trigger_execution_n8n(self, mock_enqueue):
        playbook = frappe.get_doc({
            "doctype": "Playbook",
            "playbook_name": f"Test Enqueue Playbook {frappe.generate_hash()}",
            "document_type": "ToDo",
            "doc_event": "after_insert",
            "provider": "n8n",
            "status": "Enabled",
            "enabled": 1
        }).insert(ignore_links=True)

        todo = frappe.get_doc({"doctype": "ToDo", "description": "Test Enqueue"}).insert()

        execution = frappe.get_doc({
            "doctype": "Playbook Execution",
            "playbook": playbook.name,
            "reference_doctype": "ToDo",
            "reference_name": todo.name,
            "status": "queued"
        }).insert(ignore_permissions=True, ignore_links=True)

        enqueue_trigger_execution(execution.name)

        mock_enqueue.assert_called_with(
            "frappe_playbook.playbook.doctype.playbook_execution.playbook_execution.trigger_execution",
            execution_name=execution.name,
            queue="high"
        )

    def test_cancel_and_delete_execution(self):
        playbook = frappe.get_doc({
            "doctype": "Playbook",
            "playbook_name": f"Test Cancel Playbook {frappe.generate_hash()}",
            "document_type": "ToDo",
            "doc_event": "after_insert",
            "status": "Enabled",
            "enabled": 1
        }).insert(ignore_links=True)

        todo = frappe.get_doc({
            "doctype": "ToDo",
            "description": "Test Cancel Execution"
        }).insert()

        execution = frappe.get_doc({
            "doctype": "Playbook Execution",
            "playbook": playbook.name,
            "reference_doctype": "ToDo",
            "reference_name": todo.name,
            "status": "running"
        }).insert(ignore_permissions=True, ignore_links=True)

        self.assertTrue(execution.cancel())
        self.assertEqual(execution.status, "canceled")

        self.assertFalse(execution.cancel())

        execution.delete()
        self.assertFalse(frappe.db.exists("Playbook Execution", execution.name))

    def test_playbook_cascade_on_delete(self):
        playbook = frappe.get_doc({
            "doctype": "Playbook",
            "playbook_name": f"Test Cascade PB {frappe.generate_hash()}",
            "document_type": "ToDo",
            "doc_event": "after_insert",
            "status": "Enabled",
            "enabled": 1
        }).insert(ignore_links=True)

        todo = frappe.get_doc({
            "doctype": "ToDo",
            "description": "Test Cascade"
        }).insert()

        event = frappe.get_doc({
            "doctype": "Playbook Event",
            "playbook": playbook.name,
            "reference_doctype": "ToDo",
            "reference_name": todo.name,
            "event_type": "after_insert"
        }).insert(ignore_permissions=True, ignore_links=True)

        execution = frappe.get_doc({
            "doctype": "Playbook Execution",
            "playbook": playbook.name,
            "playbook_event": event.name,
            "reference_doctype": "ToDo",
            "reference_name": todo.name,
            "status": "running"
        }).insert(ignore_permissions=True, ignore_links=True)

        frappe.delete_doc("Playbook", playbook.name, ignore_permissions=True)

        self.assertFalse(frappe.db.exists("Playbook", playbook.name))
        self.assertFalse(frappe.db.exists("Playbook Event", event.name))
        self.assertFalse(frappe.db.exists("Playbook Execution", execution.name))

    def test_event_cascade_on_delete(self):
        playbook = frappe.get_doc({
            "doctype": "Playbook",
            "playbook_name": f"Test Event Cascade PB {frappe.generate_hash()}",
            "document_type": "ToDo",
            "doc_event": "after_insert",
            "status": "Enabled",
            "enabled": 1
        }).insert(ignore_links=True)

        todo = frappe.get_doc({
            "doctype": "ToDo",
            "description": "Test Event Cascade"
        }).insert()

        event = frappe.get_doc({
            "doctype": "Playbook Event",
            "playbook": playbook.name,
            "reference_doctype": "ToDo",
            "reference_name": todo.name,
            "event_type": "after_insert"
        }).insert(ignore_permissions=True, ignore_links=True)

        execution = frappe.get_doc({
            "doctype": "Playbook Execution",
            "playbook": playbook.name,
            "playbook_event": event.name,
            "reference_doctype": "ToDo",
            "reference_name": todo.name,
            "status": "running"
        }).insert(ignore_permissions=True, ignore_links=True)

        frappe.delete_doc("Playbook Event", event.name, ignore_permissions=True)

        self.assertFalse(frappe.db.exists("Playbook Event", event.name))
        self.assertFalse(frappe.db.exists("Playbook Execution", execution.name))

    def test_bulk_cancel_and_delete(self):
        playbook = frappe.get_doc({
            "doctype": "Playbook",
            "playbook_name": f"Test Bulk PB {frappe.generate_hash()}",
            "document_type": "ToDo",
            "doc_event": "after_insert",
            "status": "Enabled",
            "enabled": 1
        }).insert(ignore_links=True)

        todo = frappe.get_doc({
            "doctype": "ToDo",
            "description": "Test Bulk"
        }).insert()

        execution1 = frappe.get_doc({
            "doctype": "Playbook Execution",
            "playbook": playbook.name,
            "reference_doctype": "ToDo",
            "reference_name": todo.name,
            "status": "running"
        }).insert(ignore_permissions=True, ignore_links=True)

        execution2 = frappe.get_doc({
            "doctype": "Playbook Execution",
            "playbook": playbook.name,
            "reference_doctype": "ToDo",
            "reference_name": todo.name,
            "status": "queued"
        }).insert(ignore_permissions=True, ignore_links=True)

        for ex_name in [execution1.name, execution2.name]:
            doc = frappe.get_doc("Playbook Execution", ex_name)
            doc.cancel()

        doc1 = frappe.get_doc("Playbook Execution", execution1.name)
        doc2 = frappe.get_doc("Playbook Execution", execution2.name)

        self.assertEqual(doc1.status, "canceled")
        self.assertEqual(doc2.status, "canceled")

        for ex_name in [execution1.name, execution2.name]:
            frappe.delete_doc("Playbook Execution", ex_name, ignore_permissions=True, force=True)

        self.assertFalse(frappe.db.exists("Playbook Execution", execution1.name))
        self.assertFalse(frappe.db.exists("Playbook Execution", execution2.name))

    def test_enqueue_trigger_executions_patch(self):
        playbook = frappe.get_doc({
            "doctype": "Playbook",
            "playbook_name": f"Test Patch Playbook {frappe.generate_hash()}",
            "document_type": "ToDo",
            "doc_event": "after_insert",
            "status": "Enabled",
            "enabled": 1
        }).insert(ignore_links=True)

        todo = frappe.get_doc({"doctype": "ToDo", "description": "Test Patch"}).insert()

        execution = frappe.get_doc({
            "doctype": "Playbook Execution",
            "playbook": playbook.name,
            "reference_doctype": "ToDo",
            "reference_name": todo.name,
            "status": "queued"
        }).insert(ignore_permissions=True, ignore_links=True)

        from frappe_playbook.patches.enqueue_trigger_executions import execute
        execute()

        jobs = frappe.get_all("FS Job", filters={"status": "queued"}, fields=["arguments"])
        found = False
        for job in jobs:
            if job.arguments and execution.name in job.arguments:
                found = True
                break
        self.assertTrue(found)

        execute()

    @patch("frappe_playbook.playbook.doctype.playbook_execution.playbook_execution.enqueue")
    def test_replay_resets_status_to_queued(self, mock_enqueue):
        playbook = frappe.get_doc({
            "doctype": "Playbook",
            "playbook_name": f"Test Replay PB {frappe.generate_hash()}",
            "document_type": "ToDo",
            "doc_event": "after_insert",
            "status": "Enabled",
            "enabled": 1
        }).insert(ignore_links=True)

        todo = frappe.get_doc({"doctype": "ToDo", "description": "Test Replay"}).insert()

        execution = frappe.get_doc({
            "doctype": "Playbook Execution",
            "playbook": playbook.name,
            "reference_doctype": "ToDo",
            "reference_name": todo.name,
            "status": "error"
        }).insert(ignore_permissions=True, ignore_links=True)

        from frappe_playbook.playbook.doctype.playbook_execution.playbook_execution import replay
        replay(execution.name)

        execution.reload()
        self.assertEqual(execution.status, "queued")
        mock_enqueue.assert_called_with(
            "frappe_playbook.playbook.doctype.playbook_execution.playbook_execution.trigger_execution",
            execution_name=execution.name,
            queue="high"
        )

    def test_replay_disallowed_on_active_execution(self):
        playbook = frappe.get_doc({
            "doctype": "Playbook",
            "playbook_name": f"Test Replay Active PB {frappe.generate_hash()}",
            "document_type": "ToDo",
            "doc_event": "after_insert",
            "status": "Enabled",
            "enabled": 1
        }).insert(ignore_links=True)

        todo = frappe.get_doc({"doctype": "ToDo", "description": "Test Replay Active"}).insert()

        execution = frappe.get_doc({
            "doctype": "Playbook Execution",
            "playbook": playbook.name,
            "reference_doctype": "ToDo",
            "reference_name": todo.name,
            "status": "running"
        }).insert(ignore_permissions=True, ignore_links=True)

        from frappe_playbook.playbook.doctype.playbook_execution.playbook_execution import replay
        with self.assertRaises(frappe.exceptions.ValidationError):
            replay(execution.name)

    def test_cascade_fs_job_cancel_and_delete(self):
        import json

        playbook = frappe.get_doc({
            "doctype": "Playbook",
            "playbook_name": f"Test Cascade FSJob {frappe.generate_hash()}",
            "document_type": "ToDo",
            "doc_event": "after_insert",
            "status": "Enabled",
            "enabled": 1
        }).insert(ignore_links=True)

        todo = frappe.get_doc({"doctype": "ToDo", "description": "Test Cascade FSJob"}).insert()

        execution = frappe.get_doc({
            "doctype": "Playbook Execution",
            "playbook": playbook.name,
            "reference_doctype": "ToDo",
            "reference_name": todo.name,
            "status": "running"
        }).insert(ignore_permissions=True, ignore_links=True)

        job_type = frappe.db.get_value("Controller Job Type", {"method": "dummy_method"}, "name")
        if not job_type:
            job_type = frappe.get_doc({
                "doctype": "Controller Job Type",
                "method": "dummy_method",
                "create_log": 1
            }).insert(ignore_permissions=True).name

        fs_job = frappe.get_doc({
            "doctype": "FS Job",
            "job_type": job_type,
            "job_name": "dummy_method",
            "queue": "high",
            "status": "queued",
            "arguments": json.dumps({"execution_name": execution.name})
        }).insert(ignore_permissions=True)

        # Test cancel cascades to FS Job
        execution.cancel()
        self.assertEqual(execution.status, "canceled")

        fs_job.reload()
        self.assertEqual(fs_job.status, "canceled")

        # Test delete cascades to FS Job
        execution.delete()
        self.assertFalse(frappe.db.exists("Playbook Execution", execution.name))
        self.assertFalse(frappe.db.exists("FS Job", fs_job.name))


