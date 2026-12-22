from pydantic import BaseModel, ConfigDict

class Input_File(BaseModel):
    model_config = ConfigDict(extra = 'forbid')
    filename: str

class File(Input_File):
    id: str
    status: str
