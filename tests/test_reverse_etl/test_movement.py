import copy

import pytest

from debussy.pipeline.reverse_etl.movement_parameters import (
    CsvFile,
    ReverseEtlMovementParameters,
)
from tests.test_reverse_etl.create_test_movement import (
    csv_reverse_etl_movement_dummy_phrases,
)


def test_csv_reverse_etl_movement_dummy_phrases_isinstances(inject_testing):
    movement = csv_reverse_etl_movement_dummy_phrases()
    retl_mov_param: ReverseEtlMovementParameters = movement.config.movements_parameters[
        0
    ]
    output_config: CsvFile = retl_mov_param.output_config
    assert isinstance(retl_mov_param, ReverseEtlMovementParameters)
    assert isinstance(output_config, CsvFile)


def test_data_warehouse_to_reverse_etl_phrase(inject_testing):
    movement = csv_reverse_etl_movement_dummy_phrases()
    phrase = movement.data_warehouse_to_reverse_etl_phrase
    # simply execute the query given
    assert phrase._setup["reverse_etl_query"] == "reverse_etl_query_test"
    # build the uri from {project}.{dataset}.{composition_name}_{extraction_name}
    assert phrase._setup["reverse_etl_table_uri"] == (
        "project_test."
        "reverse_etl_dataset_test."
        "composition_name_"
        "test_extraction_name_test"
    )


def test_data_warehouse_reverse_etl_to_storage_phrase(inject_testing):
    movement = csv_reverse_etl_movement_dummy_phrases()
    phrase = movement.data_warehouse_reverse_etl_to_storage_phrase
    assert phrase._setup["extraction_query"] == "extraction_query_from_temp_test"
    assert phrase._setup["storage_uri_prefix"] == (
        "gs://reverse_etl_bucket_test/"
        "composition_name_test/extraction_name_test/file_name_test.format"
    )


def test_storage_to_destination_phrase(inject_testing):
    movement = csv_reverse_etl_movement_dummy_phrases()
    phrase = movement.storage_to_destination_phrase
    assert phrase._setup["storage_uri_prefix"] == (
        "gs://reverse_etl_bucket_test/"
        "composition_name_test/extraction_name_test/file_name_test.format"
    )


def _with_extraction_query(movement, query):
    """The movement's parameters with another ``extraction_query_from_temp``."""
    parameters = copy.copy(movement.movement_parameters)
    # The dataclass is frozen, and ``dataclasses.replace`` would build the
    # output config again from an object that is already built.
    object.__setattr__(parameters, "extraction_query_from_temp", query)
    return parameters


def _extraction_query(movement, query):
    movement.movement_parameters = _with_extraction_query(movement, query)
    return movement.datawarehouse_reverse_etl_extraction_query


def test_extraction_query_inline_is_formatted(inject_testing):
    movement = csv_reverse_etl_movement_dummy_phrases()
    query = _extraction_query(movement, "SELECT a FROM {reverse_etl_table_uri}")
    assert query == f"SELECT a FROM {movement.reverse_etl_table_uri}"


def test_extraction_query_reads_sql_file(inject_testing, tmp_path):
    sql_file = tmp_path / "extract.sql"
    sql_file.write_text(
        "SELECT a FROM {reverse_etl_table_uri}\n"
        "WHERE day = '{{ logical_date }}' AND note = '{x}'\n",
        encoding="utf-8",
    )
    movement = csv_reverse_etl_movement_dummy_phrases()
    query = _extraction_query(movement, str(sql_file))
    # Only the table uri is replaced: Jinja and other braces are left alone.
    assert query == (
        f"SELECT a FROM {movement.reverse_etl_table_uri}\n"
        "WHERE day = '{{ logical_date }}' AND note = '{x}'\n"
    )


def test_extraction_query_sql_file_reaches_the_phrase(inject_testing, tmp_path):
    sql_file = tmp_path / "extract.sql"
    sql_file.write_text("SELECT 1 FROM {reverse_etl_table_uri}", encoding="utf-8")
    movement = csv_reverse_etl_movement_dummy_phrases()
    parameters = _with_extraction_query(movement, str(sql_file))
    movement.setup(movement_parameters=parameters)
    phrase = movement.data_warehouse_reverse_etl_to_storage_phrase
    assert phrase._setup["extraction_query"] == (
        f"SELECT 1 FROM {movement.reverse_etl_table_uri}"
    )


def test_extraction_query_missing_sql_file_raises(inject_testing, tmp_path):
    movement = csv_reverse_etl_movement_dummy_phrases()
    with pytest.raises(FileNotFoundError, match="extract.sql"):
        _extraction_query(movement, str(tmp_path / "extract.sql"))


def test_extraction_query_ending_in_sql_is_still_a_query(inject_testing):
    movement = csv_reverse_etl_movement_dummy_phrases()
    assert _extraction_query(movement, "SELECT * FROM db.sql") == "SELECT * FROM db.sql"
