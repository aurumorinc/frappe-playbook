# Copyright (c) 2026, Aquiveal and contributors
# For license information, please see license.txt

from abc import ABC, abstractmethod
from typing import Any, ClassVar

import frappe
from frappe import _


class BasePlaybookProviderClient(ABC):
	"""Abstract base class defining the contract for all Playbook execution providers."""

	@abstractmethod
	def trigger_execution(self, execution_name: str, payload: dict[str, Any]) -> Any:
		"""Triggers live execution of the playbook on the external provider."""
		pass

	@abstractmethod
	def trigger_test_execution(self, playbook_name: str, payload: dict[str, Any], execution_name: str) -> Any:
		"""Triggers test execution without creating persistent execution records."""
		pass

	@abstractmethod
	def stop_execution(self, provider_execution_id: str) -> Any:
		"""Stops a running execution on the external provider."""
		pass

	@abstractmethod
	def resume_execution(self, url: str, payload: dict[str, Any], execution_id: str | None = None) -> Any:
		"""Resumes a waiting execution node on the external provider."""
		pass


class PlaybookProviderRegistry:
	"""Registry to resolve provider adapter instances by name."""

	_registry: ClassVar[dict[str, type[BasePlaybookProviderClient]]] = {}

	@classmethod
	def register(cls, provider_name: str, client_cls: type[BasePlaybookProviderClient]) -> None:
		cls._registry[provider_name.lower()] = client_cls

	@classmethod
	def get_client(cls, provider_name: str, **kwargs) -> BasePlaybookProviderClient:
		client_cls = cls._registry.get(provider_name.lower())
		if not client_cls:
			frappe.throw(
				_("No provider client registered for provider: {0}").format(provider_name),
				frappe.ValidationError,
			)
		return client_cls(**kwargs)
