import frappe
from frappe_playbook.playbook.doctype.playbook_event.playbook_event import create_playbook_executions

def execute():
    existing_events = frappe.get_all("Playbook Execution", filters={"playbook_event": ["is", "set"]}, fields=["playbook_event"])
    existing_event_names = {e.playbook_event for e in existing_events if e.playbook_event}
    
    all_events = frappe.get_all("Playbook Event", fields=["name"])
    for event in all_events:
        if event.name not in existing_event_names:
            try:
                create_playbook_executions(event.name)
            except Exception as e:
                frappe.log_error(f"Failed to backfill playbook execution for event {event.name}: {str(e)}", "Backfill Playbook Execution Patch Error")
    frappe.db.commit()

