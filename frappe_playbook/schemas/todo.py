from typing import Any

from pydantic import BaseModel


class ToDoCreateRequest(BaseModel):
	playbook_execution_name: str
	template_name: str | None = None
	callback_url: str | None = None
	assignee: str | None = None
	description: str | None = None
	reference_type: str | None = None
	reference_name: str | None = None
	request_body: dict[str, Any] | str | None = None


class ToDoResponse(BaseModel):
	name: str
	status: str = "Open"
