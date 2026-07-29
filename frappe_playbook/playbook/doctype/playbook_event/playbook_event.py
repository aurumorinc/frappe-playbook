import frappe
from frappe.model.document import Document
from frappe.utils import add_days, now_datetime

class PlaybookEvent(Document):
    def after_insert(self):
        create_playbook_executions(self.name)

    def on_trash(self):
        executions = frappe.get_all("Playbook Execution", filters={"playbook_event": self.name}, fields=["name"])
        for ex in executions:
            try:
                doc = frappe.get_doc("Playbook Execution", ex.name)
                doc.delete()
            except Exception as e:
                frappe.log_error(f"Error deleting cascade execution {ex.name} from event {self.name}: {str(e)}", "Playbook Event Cascade Delete Error")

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
        # Fallback for events without a pre-linked playbook (only get active ones)
        active_playbooks = frappe.get_all(
            "Playbook",
            filters={
                "document_type": doc.doctype,
                "doc_event": event_doc.event_type,
                "enabled": 1
            }
        )
        for pb in active_playbooks:
            playbooks.append(frappe.get_doc("Playbook", pb.name))
    
    for playbook_doc in playbooks:
        if playbook_doc.meets_condition(doc):
            payload = doc.as_dict(convert_dates_to_str=True)
            execution_doc = frappe.get_doc({
                "doctype": "Playbook Execution",
                "playbook": playbook_doc.name,
                "playbook_event": event_doc.name,
                "reference_doctype": doc.doctype,
                "reference_name": doc.name,
                "status": "queued",
                "execution_data": frappe.as_json(payload)
            })
            execution_doc.insert(ignore_permissions=True)
            if not frappe.flags.in_test:
                frappe.db.commit()

def cleanup_old_playbook_events():
    threshold = add_days(now_datetime(), -30)
    events = frappe.get_all(
        "Playbook Event",
        filters={"creation": ("<", threshold)},
        fields=["name"]
    )
    for event in events:
        try:
            frappe.delete_doc("Playbook Event", event.name, ignore_permissions=True)
        except Exception as e:
            frappe.log_error(f"Error cleaning up old playbook event {event.name}: {str(e)}", "Playbook Event Cleanup Error")

