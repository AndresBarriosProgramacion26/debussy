# dbt transformation (BigQuery, Airflow only)

A `dbt_transformation` pipeline that builds `denormalized_city` from the raw tables
`mssql_sakila_city` and `mssql_sakila_country`, which the `mssql_sakila_ingestion`
example loads.

- It is written for BigQuery: its profile (`bigquery_warehouse`) is a BigQuery one, and
  its SQL uses BigQuery syntax (`QUALIFY`, `TIMESTAMP(...)`).
- It runs only on Airflow, with `pip install "debussy[airflow-gcp,dbt]"`. `debussy run`
  cannot run `dbt.run` at the moment; the plan is to support dbt (v2) in `debussy run` in
  a future release.
- dbt transformations on the Actian warehouse are not supported in 2.0: Debussy has no
  dbt provider for it (the dbt operator only fills BigQuery credentials into the profiles
  file, and the `dbt` extra installs `dbt-bigquery` only).
