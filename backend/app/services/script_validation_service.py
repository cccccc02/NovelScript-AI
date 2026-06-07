from __future__ import annotations

from typing import Any

from pydantic import ValidationError
import yaml
from yaml import YAMLError

from app.models.conversion import ScriptValidateResponse, ScriptValidationError
from app.models.script import CoreScript


class ScriptValidationService:
    def validate_yaml(self, yaml_text: str) -> ScriptValidateResponse:
        try:
            payload = yaml.safe_load(yaml_text)
        except YAMLError as exc:
            return self._invalid("yaml_parse", self._safe_message(exc))

        if not isinstance(payload, dict):
            return self._invalid("yaml_structure", "YAML content must be a mapping object.")

        try:
            script = CoreScript.model_validate(payload)
        except ValidationError as exc:
            return ScriptValidateResponse(
                valid=False,
                script=None,
                errors=[
                    ScriptValidationError(
                        type="schema_validation",
                        field=self._field_path(error.get("loc", ())),
                        message=str(error.get("msg", "Invalid field value.")),
                    )
                    for error in exc.errors()
                ],
            )

        return ScriptValidateResponse(valid=True, script=script, errors=[])

    def _invalid(self, error_type: str, message: str) -> ScriptValidateResponse:
        return ScriptValidateResponse(
            valid=False,
            script=None,
            errors=[
                ScriptValidationError(
                    type=error_type,
                    field=None,
                    message=message,
                )
            ],
        )

    def _field_path(self, location: tuple[Any, ...]) -> str | None:
        if not location:
            return None
        return ".".join(str(part) for part in location)

    def _safe_message(self, exc: YAMLError) -> str:
        return " ".join(str(exc).split())
