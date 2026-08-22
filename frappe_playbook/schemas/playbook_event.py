from typing import Any

from pydantic import BaseModel, Field


class DocumentEventPayload(BaseModel):
	doctype: str
	name: str
	doc: dict[str, Any] = Field(default_factory=dict)


class PlaybookEventSchema(BaseModel):
	name: str | None = None
	playbook: str | None = None
	reference_doctype: str
	reference_name: str
	event_type: str
