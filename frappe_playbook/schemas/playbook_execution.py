from typing import Any

from pydantic import BaseModel, Field


class ExecutionResumePayload(BaseModel):
	execution_name: str
	response_body: dict[str, Any] | str | None = None


class PlaybookExecutionSchema(BaseModel):
	name: str
	playbook: str
	playbook_event: str | None = None
	reference_doctype: str | None = None
	reference_name: str | None = None
	status: str = "queued"
	execution_data: dict[str, Any] | str | None = None
