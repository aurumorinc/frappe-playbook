from typing import Any

from pydantic import BaseModel, Field


class PlaybookRateLimitSchema(BaseModel):
	rate_limit_per_second: int | None = Field(default=None, ge=0)
	rate_limit_per_minute: int | None = Field(default=None, ge=0)
	rate_limit_per_hour: int | None = Field(default=None, ge=0)
	rate_limit_per_day: int | None = Field(default=None, ge=0)


class PlaybookSchema(BaseModel):
	name: str
	playbook_name: str | None = None
	document_type: str
	doc_event: str
	enabled: int = 1
	status: str = "Enabled"
	provider: str | None = None
	condition_type: str | None = None
	condition: str | None = None
	filters: list[dict[str, Any]] | None = None
	rate_limit: PlaybookRateLimitSchema = Field(default_factory=PlaybookRateLimitSchema)
