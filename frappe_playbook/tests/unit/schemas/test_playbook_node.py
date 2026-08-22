from frappe.tests import UnitTestCase

from frappe_playbook.schemas.playbook_node import PlaybookGraphSchema, PlaybookNodeSchema


class TestPlaybookNodeSchema(UnitTestCase):
	def test_node_schema(self):
		node = PlaybookNodeSchema(
			node_name="Trigger",
			node_type="webhook",
			disabled=False,
			retry_on_fail=True,
		)
		self.assertEqual(node.node_name, "Trigger")
		self.assertTrue(node.retry_on_fail)

	def test_graph_schema(self):
		graph = PlaybookGraphSchema(
			nodes=[PlaybookNodeSchema(node_name="N1", node_type="action")],
			connections={"N1": ["N2"]},
		)
		self.assertEqual(len(graph.nodes), 1)
		self.assertEqual(graph.connections["N1"], ["N2"])
