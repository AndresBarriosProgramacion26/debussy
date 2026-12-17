"""``docs/schemas/synthetic_to_rdbms.schema.json``: the published shape of the
``synthetic_to_rdbms`` pipeline YAML of ADR-0035 (Proposed).

No release reads this pipeline type yet. These tests keep the schema a valid
JSON Schema, check that the pipeline of the test resources and the sketch in the
spec (docs/design/synthetic-data-generation.md) follow it, and pin what it refuses.
"""

import copy
import json
import re
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMA_FILE = REPO_ROOT / "docs/schemas/synthetic_to_rdbms.schema.json"
PIPELINE_FILE = REPO_ROOT / "tests/resource/yaml/synthetic_to_rdbms/retail_oltp.yaml"
SPEC_FILE = REPO_ROOT / "docs/design/synthetic-data-generation.md"


@pytest.fixture(scope="module")
def validator():
    jsonschema = pytest.importorskip("jsonschema")
    schema = json.loads(SCHEMA_FILE.read_text())
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


@pytest.fixture
def pipeline() -> dict:
    return yaml.safe_load(PIPELINE_FILE.read_text())


def _errors(validator, document) -> list[str]:
    return [error.message for error in validator.iter_errors(document)]


def test_the_test_pipeline_follows_the_schema(validator, pipeline):
    assert _errors(validator, pipeline) == []


def test_the_spec_sketch_follows_the_schema(validator):
    blocks = re.findall(r"```yaml\n(.*?)```", SPEC_FILE.read_text(), re.DOTALL)
    assert blocks, "the spec has a YAML sketch"
    for block in blocks:
        assert _errors(validator, yaml.safe_load(block)) == []


def _movement(pipeline: dict, name: str) -> dict:
    return next(m for m in pipeline["movements"] if m["name"] == name)


def _column(movement: dict, name: str) -> dict:
    return next(c for c in movement["columns"] if c["name"] == name)


def _break_composition_type(p):
    p["composition_type"] = "rdbms_ingestion"


def _break_target_type(p):
    p["target"]["type"] = "oracle"


def _put_secret_key_in_target(p):
    p["target"]["password"] = "x"  # noqa: S105 - a placeholder the schema must refuse


def _drop_primary_key(p):
    del _movement(p, "orders")["primary_key"]


def _two_generator_kinds(p):
    _column(_movement(p, "orders"), "total")["generator"]["normal"] = {
        "mean": 1,
        "sd": 1,
    }


def _unknown_generator(p):
    _column(_movement(p, "orders"), "status")["generator"] = {"regex": "[a-z]+"}


def _unknown_column_type(p):
    _column(_movement(p, "orders"), "total")["type"] = "INT64"  # a BigQuery name


def _fraction_above_one(p):
    _column(_movement(p, "customers"), "email")["null_fraction"] = 1.5


def _inline_code(p):
    _movement(p, "payments")["generator"]["callable"]["function"] = (
        "lambda ctx: ctx.rows"
    )


def _file_path_callable(p):
    _movement(p, "payments")["generator"]["callable"]["function"] = (
        "./generators.py:payments"
    )


def _two_rates(p):
    _movement(p, "orders")["volume"]["per_day"] = 100


def _short_seasonality(p):
    _movement(p, "orders")["volume"]["seasonality"]["weekday"] = [1.0, 1.0]


def _bad_duration(p):
    _movement(p, "customers")["volume"]["history"] = "2 years"


def _foreign_key_without_movement(p):
    del _movement(p, "orders")["foreign_keys"][0]["references"]["movement"]


@pytest.mark.parametrize(
    "change",
    [
        _break_composition_type,
        _break_target_type,
        _put_secret_key_in_target,
        _drop_primary_key,
        _two_generator_kinds,
        _unknown_generator,
        _unknown_column_type,
        _fraction_above_one,
        _inline_code,
        _file_path_callable,
        _two_rates,
        _short_seasonality,
        _bad_duration,
        _foreign_key_without_movement,
    ],
)
def test_the_schema_refuses(validator, pipeline, change):
    broken = copy.deepcopy(pipeline)
    change(broken)
    assert _errors(validator, broken)
