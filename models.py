from pydantic import BaseModel, ConfigDict, Field

class Input_File(BaseModel):
    model_config = ConfigDict(extra = 'forbid')
    filename: str
    text: str = Field(default="", max_length=20_000)

class File(Input_File):
    id: str
    status: str
    summary: str | None = None