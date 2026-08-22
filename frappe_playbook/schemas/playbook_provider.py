from pydantic import BaseModel


class PlaybookProviderSchema(BaseModel):
	provider_name: str
	enabled: int = 1
	is_default: int = 0
