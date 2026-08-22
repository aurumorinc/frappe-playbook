from frappe.tests import UnitTestCase

from frappe_playbook.schemas.todo import ToDoCreateRequest, ToDoResponse


class TestToDoSchema(UnitTestCase):
	def test_todo_create_request(self):
		req = ToDoCreateRequest(
			playbook_execution_name="EXEC-001",
			description="Test ToDo",
			assignee="admin@example.com",
		)
		self.assertEqual(req.playbook_execution_name, "EXEC-001")
		self.assertEqual(req.description, "Test ToDo")

	def test_todo_response(self):
		res = ToDoResponse(name="TODO-001", status="Open")
		self.assertEqual(res.name, "TODO-001")
