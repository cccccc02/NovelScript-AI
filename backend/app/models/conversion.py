from typing import Literal

from pydantic import BaseModel, ConfigDict

from app.models.script import CoreScript


class ConversionModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class ExampleDemoConvertRequest(ConversionModel):
    mode: Literal["example_demo"]
    example_id: str = "default"


class ExampleDemoConvertResponse(ConversionModel):
    status: Literal["success"]
    mode: Literal["example_demo"]
    example_id: str
    script: CoreScript
