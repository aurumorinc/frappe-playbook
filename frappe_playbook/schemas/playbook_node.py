from typing import Any

from pydantic import BaseModel, Field


class PlaybookNodeSchema(BaseModel):
	node_name: str
	node_type: str
	disabled: bool = False
	retry_on_fail: bool = False
	on_error: str = ""
	parameters: dict[str, Any] = Field(default_factory=dict)


class PlaybookGraphSchema(BaseModel):
	nodes: list[PlaybookNodeSchema] = Field(default_factory=list)
	connections: dict[str, Any] = Field(default_factory=dict)
