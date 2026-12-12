"""The end-to-end matrix script (``tests/e2e/matrix.py``): its cases, its
filters, and the pipelines it writes, which must plan with the CLI. The
script itself runs against real databases, by hand."""

import io

import pytest

from debussy import cli
from tests.e2e import matrix


@pytest.fixture
def settings(tmp_path):
    config = tmp_path / "e2e.toml"
    config.write_text(
        f'home = "{tmp_path}/home"\nvenv_local = "{tmp_path}/venv"\n'
        "[sources.ingres]\n"
        'connection_variable = "E2E_TEST_INGRES"\n'
        "[warehouses.duckdb]\n"
    )
    return matrix.Settings.load(config)


def test_every_combination_is_a_case():
    cases = matrix.all_cases()
    assert len(cases) == 2 * 3 * 2 * 2 + 3 * 2 * 2
    assert len({case.id for case in cases}) == len(cases)
    assert matrix.Case("ingestion", "actian", "spark", "airflow", "ingres").id == (
        "e2e_ingestion_ingres_actian_spark_airflow"
    )


def test_a_filter_adds_the_ingestion_a_reverse_etl_reads():
    chosen = matrix.select(
        matrix.all_cases(), matrix.parse_filter("flow=reverse_etl,warehouse=actian")
    )
    assert [case.id for case in chosen][0] == (
        "e2e_ingestion_sqlite_actian_pandas_local"
    )
    assert len(chosen) == 5
    only_sources = matrix.select(
        matrix.all_cases(), matrix.parse_filter("source=ingres,engine=spark+pandas")
    )
    assert {case.flow for case in only_sources} == {"ingestion"}
    with pytest.raises(SystemExit, match="axes"):
        matrix.parse_filter("database=ingres")


def test_cases_are_skipped_with_a_reason(settings, monkeypatch):
    monkeypatch.delenv("E2E_TEST_INGRES", raising=False)
    ingres = matrix.Case("ingestion", "duckdb", "pandas", "local", "ingres")
    assert matrix.skip_reason(ingres, settings) == "not set: E2E_TEST_INGRES"
    bigquery = matrix.Case("ingestion", "bigquery", "pandas", "local")
    assert "bigquery not in the settings file" in matrix.skip_reason(bigquery, settings)
    airflow = matrix.Case("ingestion", "duckdb", "pandas", "airflow")
    assert (
        matrix.skip_reason(airflow, settings) == "no venv_airflow in the settings file"
    )
    monkeypatch.setenv("E2E_TEST_INGRES", "{}")
    assert matrix.skip_reason(ingres, settings) is None


@pytest.mark.parametrize(
    "case",
    [
        matrix.Case("ingestion", "duckdb", engine, "local", source)
        for source in matrix.SOURCES
        for engine in matrix.ENGINES
    ]
    + [matrix.Case("reverse_etl", w, "spark", "local") for w in matrix.WAREHOUSES],
    ids=lambda case: case.id,
)
def test_the_pipelines_plan(case, settings, monkeypatch):
    """Each written pipeline is valid: ``debussy plan`` builds it."""
    path = matrix.write_pipeline(case, settings)
    monkeypatch.setenv("E2E_TEST_INGRES", "{}")
    out = io.StringIO()
    code = cli.main(["plan", str(path), "--env", "examples/environment.yaml"], out=out)
    assert code == cli.EXIT_OK, out.getvalue()
    assert case.id in out.getvalue()


def test_the_commands_of_a_case(settings):
    local = matrix.steps(matrix.Case("ingestion", "duckdb", "spark", "local"), settings)
    assert len(local) == 1
    assert "--storage-root" in local[0].command
    assert local[0].command[-4:-2] == ["--storage-root", str(settings.storage_root)]
    assert "E2E_SQLITE_SAKILA_CONNECTION" in local[0].variables
    settings.venv_airflow = settings.venv_local
    airflow = matrix.steps(
        matrix.Case("reverse_etl", "duckdb", "pandas", "airflow"), settings
    )
    assert [step.command[1:3] for step in airflow] == [
        ["dags", "reserialize"],
        ["dags", "test"],
    ]
    assert airflow[1].command[-1] == matrix.REVERSE_ETL_DATE
    assert airflow[1].variables["DEBUSSY_TEST_PIPELINES"] == (
        "tests/e2e/e2e_reverse_etl_duckdb_pandas_airflow"
    )


def test_setup_airflow_prepares_the_dags_folder(settings, monkeypatch):
    settings.venv_airflow = settings.venv_local
    commands = []
    monkeypatch.setattr(
        matrix, "run_step", lambda step, log, dry_run: commands.append(step) or True
    )
    case = matrix.Case("ingestion", "duckdb", "pandas", "airflow")
    assert "no Airflow loader" in matrix.skip_reason(case, settings)
    for _ in range(2):  # a second setup keeps what is there
        matrix.setup_airflow(settings, io.StringIO(), dry_run=False)
    dags = settings.airflow_home / "dags"
    assert (dags / "tests").resolve() == settings.home / "pipelines" / "tests"
    assert (dags / ".airflowignore").read_text() == "tests/\n"
    assert "load_dags" in (dags / "debussy_tests.py").read_text()
    assert [step.command[1:] for step in commands] == [["db", "migrate"]] * 2
    assert matrix.skip_reason(case, settings) is None


def test_strict_fails_on_a_case_that_cannot_run(settings, tmp_path, monkeypatch):
    config = tmp_path / "e2e.toml"
    monkeypatch.setattr(matrix, "prepare", lambda *args: None)
    only = "flow=ingestion,source=sqlite,orchestrator=airflow,engine=pandas"
    # No venv_airflow: the case is skipped, which --strict turns into a failure.
    assert matrix.main(["--config", str(config), "--only", only, "--dry-run"]) == 0
    assert (
        matrix.main(["--config", str(config), "--only", only, "--dry-run", "--strict"])
        == 1
    )
    # A warehouse left out of the settings file is skipped without failing.
    only = "source=sqlite,warehouse=bigquery,orchestrator=local"
    assert (
        matrix.main(["--config", str(config), "--only", only, "--dry-run", "--strict"])
        == 0
    )
