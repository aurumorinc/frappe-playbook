import frappe

from frappe_playbook.playbook.doctype.playbook.playbook import update_all_playbook_rate_limits


def after_migrate() -> None:
	"""Rehydrate Redis rate-limit configs for all active playbooks after bench migrate."""
	update_all_playbook_rate_limits()
