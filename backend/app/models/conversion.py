from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.script import CoreScript


MAX_YAML_TEXT_LENGTH = 200_000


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


class ScriptValidateRequest(ConversionModel):
    yaml_text: str = Field(min_length=1, max_length=MAX_YAML_TEXT_LENGTH)

    @field_validator("yaml_text")
    @classmethod
    def yaml_text_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("yaml_text must not be blank")
        return value


class ScriptValidationError(ConversionModel):
    type: Literal["yaml_parse", "yaml_structure", "schema_validation"]
    message: str
    field: str | None = None


class ScriptValidateResponse(ConversionModel):
    valid: bool
    script: CoreScript | None = None
    errors: list[ScriptValidationError]


class ScriptExportRequest(ConversionModel):
    format: Literal["yaml", "markdown"]
    script: CoreScript
