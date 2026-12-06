from __future__ import annotations

import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator, FormatChecker, ValidationError


CONTRACT = Path(__file__).resolve().parents[3] / "contracts/target-response-attestation/v1"
SCHEMA = json.loads((CONTRACT / "schema.json").read_text(encoding="utf-8"))
VALIDATOR = Draft202012Validator(SCHEMA, format_checker=FormatChecker())


def test_target_response_attestation_v1_schema_and_shared_fixtures() -> None:
    Draft202012Validator.check_schema(SCHEMA)
    valid = json.loads((CONTRACT / "fixtures/valid-claims.json").read_text(encoding="utf-8"))
    VALIDATOR.validate(valid)

    unsupported = json.loads((CONTRACT / "fixtures/invalid-unsupported-version.json").read_text(encoding="utf-8"))
    with pytest.raises(ValidationError):
        VALIDATOR.validate(unsupported)


def test_target_response_attestation_v2_schema_and_shared_fixtures() -> None:
    contract = CONTRACT.parent / "v2"
    schema = json.loads((contract / "schema.json").read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    valid = json.loads((contract / "fixtures/valid-claims.json").read_text(encoding="utf-8"))
    validator.validate(valid)
    unsupported = json.loads((contract / "fixtures/invalid-unsupported-version.json").read_text(encoding="utf-8"))
    with pytest.raises(ValidationError):
        validator.validate(unsupported)

    missing_manifest = dict(valid)
    del missing_manifest["model_manifest_sha256"]
    with pytest.raises(ValidationError):
        validator.validate(missing_manifest)


def test_target_response_attestation_v3_schema_and_shared_fixtures() -> None:
    contract = CONTRACT.parent / "v3"
    schema = json.loads((contract / "schema.json").read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    valid = json.loads((contract / "fixtures/valid-claims.json").read_text(encoding="utf-8"))
    validator.validate(valid)
    unsupported = json.loads((contract / "fixtures/invalid-unsupported-version.json").read_text(encoding="utf-8"))
    with pytest.raises(ValidationError):
        validator.validate(unsupported)
    missing_route = dict(valid)
    del missing_route["route_plan_sha256"]
    with pytest.raises(ValidationError):
        validator.validate(missing_route)
