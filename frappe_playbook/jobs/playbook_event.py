import frappe
from frappe.utils import add_days, now_datetime


def create_playbook_event(doc, method):
	if frappe.flags.in_import or frappe.flags.in_patch or frappe.flags.in_install:
		return

	if doc.doctype in (
		"FS Job",
		"FS Event",
		"FS Match Condition",
		"Error Log",
		"Controller Job Log",
		"Controller Job Type",
		"Playbook Execution",
		"Playbook Event",
	):
		return

	# Find all matching enabled playbooks
	playbooks = frappe.get_all(
		"Playbook",
		filters={"document_type": doc.doctype, "doc_event": method, "enabled": 1},
		fields=["name"],
	)

	for pb in playbooks:
		try:
			event_doc = frappe.get_doc(
				{
					"doctype": "Playbook Event",
					"playbook": pb.name,
					"reference_doctype": doc.doctype,
					"reference_name": doc.name,
					"event_type": method,
				}
			)
			event_doc.insert(ignore_permissions=True)
		except Exception as e:
			frappe.log_error(
				f"Error creating playbook event for playbook {pb.name}: {e!s}",
				"Create Playbook Event Error",
			)


def create_playbook_executions(event_name):
	if not frappe.db.exists("Playbook Event", event_name):
		return

	event_doc = frappe.get_doc("Playbook Event", event_name)

	if not frappe.db.exists(event_doc.reference_doctype, event_doc.reference_name):
		return

	doc = frappe.get_doc(event_doc.reference_doctype, event_doc.reference_name)

	playbooks = []
	if event_doc.playbook:
		if frappe.db.exists("Playbook", event_doc.playbook):
			pb_doc = frappe.get_doc("Playbook", event_doc.playbook)
			playbooks.append(pb_doc)
	else:
		active_playbooks = frappe.get_all(
			"Playbook",
			filters={"document_type": doc.doctype, "doc_event": event_doc.event_type, "enabled": 1},
		)
		for pb in active_playbooks:
			playbooks.append(frappe.get_doc("Playbook", pb.name))

	for playbook_doc in playbooks:
		if playbook_doc.meets_condition(doc):
			payload = doc.as_dict(convert_dates_to_str=True)
			execution_doc = frappe.get_doc(
				{
					"doctype": "Playbook Execution",
					"playbook": playbook_doc.name,
					"playbook_event": event_doc.name,
					"reference_doctype": doc.doctype,
					"reference_name": doc.name,
					"status": "queued",
					"execution_data": frappe.as_json(payload),
				}
			)
			execution_doc.insert(ignore_permissions=True)
			if not frappe.flags.in_test:
				frappe.db.commit()


def cleanup_old_playbook_events():
	threshold = add_days(now_datetime(), -30)
	events = frappe.get_all(
		"Playbook Event",
		filters={"creation": ("<", threshold)},
		fields=["name"],
	)
	for event in events:
		try:
			frappe.delete_doc("Playbook Event", event.name, ignore_permissions=True)
		except Exception as e:
			frappe.log_error(
				f"Error cleaning up old playbook event {event.name}: {e!s}",
				"Playbook Event Cleanup Error",
			)
